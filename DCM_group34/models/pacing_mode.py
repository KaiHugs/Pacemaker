from dataclasses import dataclass, field
from typing import Dict, Any, List
from enum import Enum
import numpy as np

class PacingMode(Enum):
    OFF = "Off"
    AOO = "AOO"
    VOO = "VOO"
    AAI = "AAI"
    VVI = "VVI"
    AOOR = "AOOR"
    VOOR = "VOOR"
    AAIR = "AAIR"
    VVIR = "VVIR"
    DDD = "DDD"
    DDDR = "DDDR"

# Parameter configuration
PARAMETERS = [
    'Lower Rate Limit', 'Upper Rate Limit', 'Maximum Sensor Rate', 'Fixed AV Delay', 
    'Dynamic AV Delay', 'Sensed AV Delay Offset', 'Atrial Amplitude', 'Ventricular Amplitude', 
    'Atrial Pulse Width', 'Ventricular Pulse Width', 'Atrial Sensitivity', 'Ventricular Sensitivity',
    'VRP', 'ARP', 'PVARP', 'PVARP Extension', 'Hysteresis', 'Rate Smoothing', 'ATR Duration', 
    'ATR Fallback Mode', 'ATR Fallback Time', 'Activity Threshold', 'Reaction Time', 
    'Response Factor', 'Recovery Time'
]

NOMINAL_VALUES = {
    'Lower Rate Limit': 60, 'Upper Rate Limit': 120, 'Maximum Sensor Rate': 120, 
    'Fixed AV Delay': 150, 'Dynamic AV Delay': 'Off', 'Sensed AV Delay Offset': 'Off',
    'Atrial Amplitude': 0.5, 'Ventricular Amplitude': 0.5, 'Atrial Pulse Width': 1, 
    'Ventricular Pulse Width': 1, 'Atrial Sensitivity': 0.5, 'Ventricular Sensitivity': 0.5,
    'VRP': 320, 'ARP': 250, 'PVARP': 250, 'PVARP Extension': 'Off', 'Hysteresis': 'Off', 
    'Rate Smoothing': 'Off', 'ATR Duration': 20, 'ATR Fallback Mode': 'Off', 'ATR Fallback Time': 1,
    'Activity Threshold': 'Med', 'Reaction Time': 30, 'Response Factor': 8, 'Recovery Time': 5
}

# Convert numpy arrays to regular Python lists to avoid numpy type issues
PARAMETER_RANGES = {
    'Lower Rate Limit': [[i for i in range(30, 50, 5)] + [i for i in range(50, 91, 1)] + [i for i in range(95, 180, 5)], "ppm"],
    'Upper Rate Limit': [[i for i in range(50, 180, 5)], "ppm"],
    'Maximum Sensor Rate': [[i for i in range(50, 176, 5)], 'ppm'],
    'Fixed AV Delay': [[i for i in range(70, 301, 10)], 'ms'],
    'Dynamic AV Delay': [["Off", "On"], ''],
    'Sensed AV Delay Offset': [["Off"] + [i for i in range(-10, -101, -10)], 'ms'],
    'Atrial Amplitude': [["Off"] + [float(round(i, 1)) for i in np.arange(0.1, 5.1, 0.1)], "V"],  # Convert to Python floats
    'Ventricular Amplitude': [["Off"] + [float(round(i, 1)) for i in np.arange(0.1, 5.1, 0.1)], "V"],  # Convert to Python floats
    'Atrial Pulse Width': [[i for i in range(1, 31)], "ms"],
    'Ventricular Pulse Width': [[i for i in range(1, 31)], "ms"],
    'Atrial Sensitivity': [[float(round(i, 1)) for i in np.arange(0, 5.1, 0.1)], 'V'],
    'Ventricular Sensitivity': [[float(round(i, 1)) for i in np.arange(0, 5.1, 0.1)], 'V'],
    'VRP': [[i for i in range(150, 510, 10)], "ms"],
    'ARP': [[i for i in range(150, 510, 10)], "ms"],
    'PVARP': [[i for i in range(150, 501, 10)], 'ms'],
    'PVARP Extension': [["Off"] + [i for i in range(50, 401, 50)], 'ms'],
    'Hysteresis': [["Off"] + [i for i in range(30, 50, 5)] + [i for i in range(50, 91, 1)] + [i for i in range(95, 180, 5)], 'ppm'],
    'Rate Smoothing': [["Off", 3, 6, 9, 12, 15, 18, 21, 25], '%'],
    'ATR Duration': [[10] + [i for i in range(20, 81, 20)] + [i for i in range(100, 2001, 100)], 'cc'],
    'ATR Fallback Mode': [["Off", "On"], ''],
    'ATR Fallback Time': [[i for i in range(1, 6)], 'min'],
    'Activity Threshold': [['V-Low', 'Low', 'Med-Low', 'Med', 'Med-High', 'High', 'V-High'], ''],
    'Reaction Time': [[i for i in range(10, 51, 10)], 'sec'],
    'Response Factor': [[i for i in range(1, 17)], ''],
    'Recovery Time': [[i for i in range(2, 17)], 'min']
}

# Mode to parameter mapping
MODE_PARAMETERS = {
    'AOO': [0, 1, 6, 8],
    'VOO': [0, 1, 7, 9],
    'AAI': [0, 1, 6, 8, 10, 13, 14, 16, 17],
    'VVI': [0, 1, 7, 9, 11, 12, 16, 17],
    'AOOR': [0, 1, 2, 6, 8, 21, 22, 23, 24],
    'AAIR': [0, 1, 2, 6, 8, 10, 13, 14, 16, 17, 21, 22, 23, 24],
    'VOOR': [0, 1, 2, 7, 9, 21, 22, 23, 24],
    'VVIR': [0, 1, 2, 7, 9, 11, 12, 16, 17, 21, 22, 23, 24],
    'DDD': [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
    'DDDR': [i for i in range(25)]
}

# Tolerance values
TOLERANCE = {
    'Lower Rate Limit': [8, "ms"],
    'Upper Rate Limit': [8, "ms"],
    'Maximum Sensor Rate': [4, 'ms'],
    'Fixed AV Delay': [8, 'ms'],
    'Atrial Amplitude': [12, "%"],
    'Ventricular Amplitude': [12, "%"],
    'Atrial Pulse Width': [0.2, "ms"],
    'Ventricular Pulse Width': [0.2, "ms"],
    'VRP': [8, "ms"],
    'ARP': [8, "ms"],
    'PVARP': [8, 'ms'],
    'Atrial Sensitivity': [20, "%"],
    'Ventricular Sensitivity': [20, '%'],
    'Reaction Time': [3, 's'],
    'Recovery Time': [30, 's'],
    'Rate Smoothing': [1, '%']
}

@dataclass
class PacemakerParameters:
    # Initialize all parameters with nominal values
    lower_rate_limit: int = field(default_factory=lambda: NOMINAL_VALUES['Lower Rate Limit'])
    upper_rate_limit: int = field(default_factory=lambda: NOMINAL_VALUES['Upper Rate Limit'])
    maximum_sensor_rate: int = field(default_factory=lambda: NOMINAL_VALUES['Maximum Sensor Rate'])
    fixed_av_delay: int = field(default_factory=lambda: NOMINAL_VALUES['Fixed AV Delay'])
    dynamic_av_delay: str = field(default_factory=lambda: NOMINAL_VALUES['Dynamic AV Delay'])
    sensed_av_delay_offset: str = field(default_factory=lambda: NOMINAL_VALUES['Sensed AV Delay Offset'])
    atrial_amplitude: float = field(default_factory=lambda: NOMINAL_VALUES['Atrial Amplitude'])
    ventricular_amplitude: float = field(default_factory=lambda: NOMINAL_VALUES['Ventricular Amplitude'])
    atrial_pulse_width: int = field(default_factory=lambda: NOMINAL_VALUES['Atrial Pulse Width'])  # Changed to int
    ventricular_pulse_width: int = field(default_factory=lambda: NOMINAL_VALUES['Ventricular Pulse Width'])  # Changed to int
    atrial_sensitivity: float = field(default_factory=lambda: NOMINAL_VALUES['Atrial Sensitivity'])
    ventricular_sensitivity: float = field(default_factory=lambda: NOMINAL_VALUES['Ventricular Sensitivity'])
    vrp: int = field(default_factory=lambda: NOMINAL_VALUES['VRP'])
    arp: int = field(default_factory=lambda: NOMINAL_VALUES['ARP'])
    pvarp: int = field(default_factory=lambda: NOMINAL_VALUES['PVARP'])
    pvarp_extension: str = field(default_factory=lambda: NOMINAL_VALUES['PVARP Extension'])
    hysteresis: str = field(default_factory=lambda: NOMINAL_VALUES['Hysteresis'])
    rate_smoothing: str = field(default_factory=lambda: NOMINAL_VALUES['Rate Smoothing'])
    atr_duration: int = field(default_factory=lambda: NOMINAL_VALUES['ATR Duration'])
    atr_fallback_mode: str = field(default_factory=lambda: NOMINAL_VALUES['ATR Fallback Mode'])
    atr_fallback_time: int = field(default_factory=lambda: NOMINAL_VALUES['ATR Fallback Time'])
    activity_threshold: str = field(default_factory=lambda: NOMINAL_VALUES['Activity Threshold'])
    reaction_time: int = field(default_factory=lambda: NOMINAL_VALUES['Reaction Time'])
    response_factor: int = field(default_factory=lambda: NOMINAL_VALUES['Response Factor'])
    recovery_time: int = field(default_factory=lambda: NOMINAL_VALUES['Recovery Time'])
    
    def __post_init__(self):
        """Ensure pulse widths are integers"""
        self.atrial_pulse_width = int(self.atrial_pulse_width)
        self.ventricular_pulse_width = int(self.ventricular_pulse_width)
    
    def get_parameters_for_mode(self, mode: str) -> Dict[str, Any]:
        """Get only the parameters relevant to the specified mode"""
        if mode == "Off":
            return {}  # Off mode has no parameters
        
        param_indices = MODE_PARAMETERS.get(mode, [])
        all_params = self.__dict__
        relevant_params = {}
        
        for idx in param_indices:
            if idx < len(PARAMETERS):
                param_name = PARAMETERS[idx]
                # Convert snake_case to the original parameter name format
                param_key = param_name.lower().replace(' ', '_')
                if param_key in all_params:
                    relevant_params[param_name] = all_params[param_key]
        
        return relevant_params
    
    def set_parameters_for_mode(self, mode: str, parameters: Dict[str, Any]):
        """Set parameters for a specific mode"""
        if mode == "Off":
            return  # Off mode has no parameters to set
        
        for param_name, value in parameters.items():
            param_key = param_name.lower().replace(' ', '_')
            if hasattr(self, param_key):
                # Ensure proper type conversion
                current_type = type(getattr(self, param_key))
                if current_type == int and isinstance(value, (int, float)):
                    setattr(self, param_key, int(value))
                elif current_type == float and isinstance(value, (int, float)):
                    setattr(self, param_key, float(value))
                else:
                    setattr(self, param_key, value)
    
    def validate_parameters(self, mode: str) -> Dict[str, str]:
        """Validate parameters for a specific mode"""
        errors = {}
        mode_params = self.get_parameters_for_mode(mode)
        
        print(f"DEBUG VALIDATION: Validating parameters for mode {mode}")
        print(f"DEBUG VALIDATION: Parameters to validate: {mode_params}")
        
        for param_name, value in mode_params.items():
            print(f"DEBUG VALIDATION: Checking {param_name} = {value} (type: {type(value)})")
            
            if param_name in PARAMETER_RANGES:
                allowed_values = PARAMETER_RANGES[param_name][0]
                print(f"DEBUG VALIDATION: Allowed values for {param_name}: {allowed_values[:10]}...")  # Show first 10
                
                # Handle numpy types and ensure proper comparison
                if hasattr(value, 'item'):  # Check if it's a numpy type
                    value = value.item()
                    print(f"DEBUG VALIDATION: Converted numpy value to: {value} (type: {type(value)})")
                
                # Convert to appropriate type for comparison
                if isinstance(value, (int, float)):
                    # For numeric comparison, handle potential floating point precision issues
                    value_to_check = round(float(value), 1)  # Round to 1 decimal place
                    print(f"DEBUG VALIDATION: Rounded value: {value_to_check}")
                    
                    # Check if rounded value exists in allowed values
                    found = False
                    for allowed_val in allowed_values:
                        # Convert allowed value to float for comparison if it's numeric
                        if allowed_val == "Off":
                            # Skip "Off" for numeric comparisons
                            continue
                        
                        try:
                            allowed_float = float(allowed_val)
                            if abs(allowed_float - value_to_check) < 0.01:  # Small tolerance
                                found = True
                                print(f"DEBUG VALIDATION: Found match with {allowed_val}")
                                break
                        except (ValueError, TypeError):
                            continue
                    
                    if not found:
                        # Also check if value is exactly "Off"
                        if value == "Off" and "Off" in allowed_values:
                            found = True
                    
                    if not found:
                        errors[param_name] = f"Value {value} not in allowed range. First few values: {allowed_values[:5]}..."
                        print(f"DEBUG VALIDATION: ERROR - {value} not found in allowed values")
                else:
                    # For non-float values, direct comparison
                    if value not in allowed_values:
                        errors[param_name] = f"Value {value} not in allowed range. First few values: {allowed_values[:5]}..."
                        print(f"DEBUG VALIDATION: ERROR - {value} not found in allowed values")
        
        print(f"DEBUG VALIDATION: Validation errors: {errors}")
        return errors
    
    @classmethod
    def get_parameter_config(cls, param_name: str):
        """Get configuration for a specific parameter"""
        return {
            'range': PARAMETER_RANGES.get(param_name, [[], ''])[0],
            'unit': PARAMETER_RANGES.get(param_name, [[], ''])[1],
            'nominal': NOMINAL_VALUES.get(param_name),
            'tolerance': TOLERANCE.get(param_name, [0, ''])
        }
    
    @classmethod
    def get_parameters_for_mode_display(cls, mode: str) -> List[str]:
        """Get parameter names for display in UI for a specific mode"""
        if mode == "Off":
            return []
        
        param_indices = MODE_PARAMETERS.get(mode, [])
        return [PARAMETERS[idx] for idx in param_indices if idx < len(PARAMETERS)]