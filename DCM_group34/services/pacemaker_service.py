from models.pacing_mode import PacemakerParameters, PacingMode
from models.egram import EgramData
from services.serial_service import SerialService
from typing import Callable

class PacemakerService:
    def __init__(self, current_user=None):
        self.current_user = current_user
        self.current_mode = PacingMode.OFF  # Default to Off mode
        self.egram_data = EgramData()
        self.parameters = self.load_current_parameters()
        
        # Initialize serial service
        self.serial_service = SerialService()
        self.is_pacing = False
        
        # Egram update callback
        self.egram_update_callback = None
    
    def connect_to_pacemaker(self, port: str = None) -> bool:
        """Connect to pacemaker via serial port"""
        success = self.serial_service.connect(port)
        if success:
            print(f"DEBUG: Connected to pacemaker on port {self.serial_service.port}")
        else:
            print("DEBUG: Failed to connect to pacemaker")
        return success
    
    def disconnect_from_pacemaker(self):
        """Disconnect from pacemaker"""
        self.stop_pacing()
        self.serial_service.disconnect()
        print("DEBUG: Disconnected from pacemaker")
    
    def load_current_parameters(self) -> PacemakerParameters:
        """Load parameters for current user and current mode"""
        if self.current_user:
            # Get parameters from user's mode-specific storage
            param_dict = self.current_user.get_parameters_for_mode(self.current_mode.value)
            # Create new parameters object and set only the relevant parameters
            params = PacemakerParameters()
            if param_dict:
                params.set_parameters_for_mode(self.current_mode.value, param_dict)
            return params
        else:
            # Fallback to default parameters
            return PacemakerParameters()
    
    def save_current_parameters(self):
        """Save current parameters to user's mode-specific storage"""
        if self.current_user and self.current_mode != PacingMode.OFF:
            mode_params = self.parameters.get_parameters_for_mode(self.current_mode.value)
            self.current_user.set_parameters_for_mode(self.current_mode.value, mode_params)
            print(f"DEBUG: Saved parameters for mode {self.current_mode.value}: {mode_params}")
    
    def set_pacing_mode(self, mode: PacingMode):
        """Change pacing mode and load appropriate parameters"""
        # Save current parameters before switching modes
        if self.current_user and self.current_mode != PacingMode.OFF:
            self.save_current_parameters()
        
        # Switch mode
        self.current_mode = mode
        
        # Load parameters for the new mode
        self.parameters = self.load_current_parameters()
        
        print(f"DEBUG: Switched to mode {mode.value}, loaded parameters: {self.parameters.get_parameters_for_mode(mode.value)}")
    
    def start_pacing(self) -> bool:
        """Start pacing with current parameters"""
        if self.current_mode == PacingMode.OFF:
            print("DEBUG: Cannot start pacing in Off mode")
            return False
        
        if not self.serial_service.is_connected:
            print("DEBUG: Not connected to pacemaker")
            return False
        
        # Convert parameters to format expected by pacemaker
        parameter_values = self._convert_parameters_to_pacemaker_format()
        
        # Send parameters to pacemaker
        success = self.serial_service.send_packet(parameter_values)
        if success:
            self.is_pacing = True
            print(f"DEBUG: Started pacing in {self.current_mode.value} mode")
            print(f"DEBUG: Sent parameters: {parameter_values}")
        else:
            print("DEBUG: Failed to send parameters to pacemaker")
        
        return success
    
    def stop_pacing(self) -> bool:
        """Stop pacing"""
        if not self.serial_service.is_connected:
            return False
        
        # Send Off mode parameters (all zeros)
        success = self.serial_service.send_packet([0] * 26)
        if success:
            self.is_pacing = False
            print("DEBUG: Stopped pacing")
        return success
    
    def _convert_parameters_to_pacemaker_format(self) -> list:
        """Convert current parameters to pacemaker packet format"""
        from services.parameter_formatter import ParameterFormatter
        
        if self.current_mode == PacingMode.OFF:
            return [0] * 26
        
        # Get current mode parameters
        mode_params = self.parameters.get_parameters_for_mode(self.current_mode.value)
        
        # Convert to pacemaker format using the formatter
        formatter = ParameterFormatter()
        formatted_data = formatter.format_parameters(self.current_mode.value, mode_params)
        
        return formatted_data
    
    def verify_parameters_on_pacemaker(self) -> bool:
        """Verify that current parameters are correctly set on pacemaker"""
        if not self.serial_service.is_connected or self.current_mode == PacingMode.OFF:
            return False
        
        expected_values = self._convert_parameters_to_pacemaker_format()
        return self.serial_service.verify_parameters(expected_values)
    
    def start_egram_monitoring(self, update_callback: Callable[[float, float], None]):
        """Start monitoring egram data"""
        if not self.serial_service.is_connected:
            return False
        
        self.egram_update_callback = update_callback
        self.serial_service.start_egram_monitoring(self._handle_egram_data)
        print("DEBUG: Started egram monitoring")
        return True
    
    def stop_egram_monitoring(self):
        """Stop monitoring egram data"""
        self.serial_service.stop_egram_monitoring()
        self.egram_update_callback = None
        print("DEBUG: Stopped egram monitoring")
    
    def _handle_egram_data(self, atrial_signal: float, ventricular_signal: float):
        """Handle incoming egram data"""
        # Add to egram data storage
        self.egram_data.add_data_point(atrial_signal, ventricular_signal)
        
        # Notify UI if callback is set
        if self.egram_update_callback:
            self.egram_update_callback(atrial_signal, ventricular_signal)
    
    def get_recent_egram_data(self, duration_seconds: int = 10):
        """Get recent egram data"""
        return self.egram_data.get_recent_data(duration_seconds)
    
    def reset_to_defaults(self):
        """Reset current mode's parameters to defaults"""
        if self.current_mode != PacingMode.OFF:
            default_params = PacemakerParameters()
            mode_params = default_params.get_parameters_for_mode(self.current_mode.value)
            self.parameters.set_parameters_for_mode(self.current_mode.value, mode_params)
            self.save_current_parameters()
    
    def reset_all_user_data(self):
        """Reset all mode parameters for the current user to defaults"""
        if self.current_user:
            default_params = PacemakerParameters()
            
            # Reset all modes to default parameters
            for mode in PacingMode:
                if mode != PacingMode.OFF:
                    mode_params = default_params.get_parameters_for_mode(mode.value)
                    self.current_user.set_parameters_for_mode(mode.value, mode_params)
            
            # Reset current parameters
            self.parameters = default_params
            return True
        return False
    
    def get_connection_status(self) -> dict:
        """Get current connection status"""
        return self.serial_service.get_connection_status()
    
    def debug_print_all_parameters(self):
        """Debug method to print all mode parameters for current user"""
        if self.current_user:
            print(f"DEBUG: All mode parameters for {self.current_user.username}:")
            for mode in PacingMode:
                if mode != PacingMode.OFF:
                    params = self.current_user.get_parameters_for_mode(mode.value)
                    print(f"  {mode.value}: {params}")
        else:
            print("DEBUG: No current user")
    
    def add_egram_data(self, atrial: float, ventricular: float, marker: str = ""):
        self.egram_data.add_data_point(atrial, ventricular, marker)