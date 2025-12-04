from models.pacing_mode import PARAMETERS, PARAMETER_RANGES
from typing import Dict, Any, List

class ParameterFormatter:
    def __init__(self):
        # Mode enumeration mapping (from mode_variables.py)
        self.mode_enumeration = {
            'Off': 0, 'AOO': 1, 'VOO': 2, 'AAI': 3, 'VVI': 4, 
            'AOOR': 5, 'VOOR': 6, 'AAIR': 7, 'VVIR': 8, 
            'DDD': 9, 'DDDR': 10
        }
        
        # Mode to parameter indices mapping (from mode_variables.py)
        self.mode_parameters = {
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

    def format_parameters(self, mode: str, parameters: Dict[str, Any]) -> List[int]:
        """Convert parameters to pacemaker packet format"""
        formatted_array = [0] * 26
        
        # Set mode index (first byte)
        if mode in self.mode_enumeration:
            formatted_array[0] = self.mode_enumeration[mode]
        
        # Set parameter values
        for param_name, value in parameters.items():
            if param_name in PARAMETERS:
                index_26 = PARAMETERS.index(param_name)
                if index_26 < 25:  # Only parameters that fit in the 26-byte packet
                    # Get the index of the value in the allowed range
                    if param_name in PARAMETER_RANGES:
                        allowed_values = PARAMETER_RANGES[param_name][0]
                        if value in allowed_values:
                            value_index = allowed_values.index(value)
                            formatted_array[index_26 + 1] = value_index
                        else:
                            # Use nominal value if current value not in range
                            print(f"Warning: Value {value} for {param_name} not in allowed range")
                            nominal_index = 0
                            formatted_array[index_26 + 1] = nominal_index
        
        return formatted_array

    def parse_parameters(self, packet_data: List[int]) -> Dict[str, Any]:
        """Convert pacemaker packet to parameter dictionary"""
        parameters = {}
        mode_index = packet_data[0]
        
        # Find mode name from index
        mode_name = 'Off'
        for name, index in self.mode_enumeration.items():
            if index == mode_index:
                mode_name = name
                break
        
        if mode_name == 'Off':
            return {'mode': 'Off'}
        
        parameters['mode'] = mode_name
        
        # Get parameter indices for this mode
        if mode_name in self.mode_parameters:
            param_indices = self.mode_parameters[mode_name]
            for idx in param_indices:
                if idx < len(PARAMETERS):
                    param_name = PARAMETERS[idx]
                    value_index = packet_data[idx + 1]  # +1 because packet_data[0] is mode
                    
                    if param_name in PARAMETER_RANGES:
                        allowed_values = PARAMETER_RANGES[param_name][0]
                        if 0 <= value_index < len(allowed_values):
                            parameters[param_name] = allowed_values[value_index]
        
        return parameters

    def get_parameter_index(self, param_name: str, value: Any) -> int:
        """Get the index of a parameter value in its allowed range"""
        if param_name in PARAMETER_RANGES:
            allowed_values = PARAMETER_RANGES[param_name][0]
            if value in allowed_values:
                return allowed_values.index(value)
        return 0