import serial
import glob
import sys
import struct
import time
import threading
from typing import Callable, Optional, List, Tuple
import logging

class SerialService:
    def __init__(self, port: str = None, baudrate: int = 115200, timeout: float = 0.02):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.packet_size = 26
        self.packet_format = ['B'] * self.packet_size
        self.is_connected = False
        self.egram_callback = None
        self.monitoring_thread = None
        self.should_monitor = False
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        logger = logging.getLogger('SerialService')
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger

    def auto_detect_port(self) -> List[str]:
        """Automatically detect available serial ports"""
        if sys.platform.startswith('win'):
            ports = ['COM%s' % (i + 1) for i in range(256)]
        elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
            ports = glob.glob('/dev/tty[A-Za-z]*')
        elif sys.platform.startswith('darwin'):
            ports = glob.glob('/dev/tty.*')
        else:
            raise EnvironmentError('Unsupported platform')

        available_ports = []
        for port in ports:
            try:
                s = serial.Serial(port)
                s.close()
                available_ports.append(port)
            except (OSError, serial.SerialException):
                pass
        
        self.logger.info(f"Detected available ports: {available_ports}")
        return available_ports

    def connect(self, port: str = None) -> bool:
        """Connect to the specified serial port"""
        if port:
            self.port = port
            
        if not self.port:
            available_ports = self.auto_detect_port()
            if available_ports:
                self.port = available_ports[0]  # Use first available port
                self.logger.info(f"Auto-selecting port: {self.port}")
            else:
                self.logger.error("No serial ports available")
                return False

        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_TWO,
                timeout=self.timeout,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False,
                write_timeout=None,
                inter_byte_timeout=None
            )
            self.is_connected = True
            self.logger.info(f"Successfully connected to {self.port}")
            return True
        except serial.SerialException as e:
            self.logger.error(f"Failed to connect to {self.port}: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        """Disconnect from serial port"""
        self.stop_egram_monitoring()
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.is_connected = False
        self.logger.info("Disconnected from serial port")

    def send_packet(self, values: List[int]) -> bool:
        """Send parameter packet to pacemaker"""
        if not self.is_connected or not self.ser:
            self.logger.error("Not connected to pacemaker")
            return False

        try:
            SYNC_BYTE = b"\x16\x55"
            packet = SYNC_BYTE 
            for format_specifier, value in zip(self.packet_format, values):
                packet += struct.pack(format_specifier, value)
            
            self.ser.write(packet)
            self.logger.debug(f"Sent packet: {values}")
            return True
        except Exception as e:
            self.logger.error(f"Error sending packet: {e}")
            return False

    def receive_packet(self) -> Optional[Tuple]:
        """Receive parameter packet from pacemaker"""
        if not self.is_connected or not self.ser:
            self.logger.error("Not connected to pacemaker")
            return None

        try:
            # Close and reopen connection for fresh read
            if self.ser and self.ser.is_open:
                self.ser.close()

            self.connect(self.port)
            
            packet = b"\x16\x22" + b'\x00' * 26
            self.ser.write(packet)
            data = self.ser.read(42)  # Read the required number of bytes

            if len(data) != 42:
                self.logger.error(f"Incomplete data received: {len(data)} bytes")
                return None

            new_format = self.packet_format.copy()
            new_format = new_format + ["d", "d"]

            values = struct.unpack('<' + ''.join(new_format), data)
            self.logger.debug(f"Received packet: {values[:26]}")
            return values[:26]
        except Exception as e:
            self.logger.error(f"Error receiving packet: {e}")
            return None

    def get_egram_data(self) -> Optional[Tuple[float, float]]:
        """Get egram data from pacemaker"""
        if not self.is_connected or not self.ser:
            self.logger.error("Not connected to pacemaker")
            return None

        try:
            # Close and reopen connection for fresh read
            if self.ser and self.ser.is_open:
                self.ser.close()

            self.connect(self.port)
            
            packet = b"\x16\x22" + b'\x00' * 26
            self.ser.write(packet)
            data = self.ser.read(42)  # Read the required number of bytes

            if len(data) != 42:
                self.logger.error(f"Incomplete egram data received: {len(data)} bytes")
                return None

            new_format = self.packet_format.copy()
            new_format = new_format + ["d", "d"]

            values = struct.unpack('<' + ''.join(new_format), data)
            egram_data = values[26:]
            self.logger.debug(f"Received egram data: {egram_data}")
            return egram_data
        except Exception as e:
            self.logger.error(f"Error getting egram data: {e}")
            return None

    def start_egram_monitoring(self, callback: Callable[[float, float], None], interval: float = 0.1):
        """Start continuous egram data monitoring"""
        if not self.is_connected:
            self.logger.error("Not connected to pacemaker")
            return

        self.egram_callback = callback
        self.should_monitor = True
        self.monitoring_thread = threading.Thread(target=self._monitor_egram, args=(interval,))
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        self.logger.info("Started egram monitoring")

    def stop_egram_monitoring(self):
        """Stop egram data monitoring"""
        self.should_monitor = False
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=1.0)
        self.logger.info("Stopped egram monitoring")

    def _monitor_egram(self, interval: float):
        """Background thread for continuous egram monitoring"""
        while self.should_monitor and self.is_connected:
            try:
                egram_data = self.get_egram_data()
                if egram_data and self.egram_callback:
                    atrial_signal, ventricular_signal = egram_data
                    self.egram_callback(atrial_signal, ventricular_signal)
                time.sleep(interval)
            except Exception as e:
                self.logger.error(f"Error in egram monitoring: {e}")
                time.sleep(interval)

    def verify_parameters(self, expected_values: List[int]) -> bool:
        """Verify that parameters on pacemaker match expected values"""
        try:
            actual_values = self.receive_packet()
            if actual_values is None:
                return False
            
            # Compare expected vs actual values
            matches = list(actual_values) == expected_values
            self.logger.info(f"Parameter verification: {'PASS' if matches else 'FAIL'}")
            return matches
        except Exception as e:
            self.logger.error(f"Error verifying parameters: {e}")
            return False

    def get_connection_status(self) -> dict:
        """Get current connection status"""
        return {
            'connected': self.is_connected,
            'port': self.port,
            'baudrate': self.baudrate
        }
    
    def check_connection_health(self) -> bool:
        """Check if the serial connection is still healthy"""
        if not self.ser or not self.ser.is_open:
            return False
        
        try:
            # Try to read port settings to verify connection
            self.ser.timeout = 0.1
            test_data = self.ser.read(1)  # Try to read one byte
            self.ser.timeout = self.timeout  # Reset timeout
            return True
        except (serial.SerialException, OSError):
            self.logger.error("Serial connection health check failed")
            self.is_connected = False
            return False