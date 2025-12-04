import json
import os
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any
from models.pacing_mode import PacingMode

@dataclass
class User:
    username: str
    password: str
    mode_parameters: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    def __post_init__(self):
        # Initialize mode_parameters if empty or ensure all modes exist
        if not self.mode_parameters:
            self.mode_parameters = self._create_default_mode_parameters()
        else:
            # Ensure all modes exist (for backward compatibility)
            default_modes = self._create_default_mode_parameters()
            for mode, params in default_modes.items():
                if mode not in self.mode_parameters:
                    self.mode_parameters[mode] = params.copy()
    
    def _create_default_mode_parameters(self) -> Dict[str, Dict[str, Any]]:
        """Create default parameters for each pacing mode"""
        from models.pacing_mode import PacemakerParameters
        
        mode_parameters = {}
        for mode in PacingMode:
            if mode != PacingMode.OFF:
                default_params = PacemakerParameters()
                mode_parameters[mode.value] = default_params.get_parameters_for_mode(mode.value)
        
        return mode_parameters
    
    def get_parameters_for_mode(self, mode: str) -> Dict[str, Any]:
        """Get parameters for a specific mode"""
        return self.mode_parameters.get(mode, {})
    
    def set_parameters_for_mode(self, mode: str, parameters: Dict[str, Any]):
        """Update parameters for a specific mode"""
        if mode != "Off":
            self.mode_parameters[mode] = parameters
    
    def get_all_modes_parameters(self) -> Dict[str, Dict[str, Any]]:
        """Get all parameters for all modes (for debugging/verification)"""
        return self.mode_parameters
    
class UserManager:
    MAX_USERS = 10
    
    def __init__(self, filename="data/users.json"):
        self.filename = filename
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        self.users = self.load_users()
    
    def load_users(self) -> List[User]:
        try:
            # Check if file exists and has content
            if not os.path.exists(self.filename) or os.path.getsize(self.filename) == 0:
                return []
                
            with open(self.filename, 'r') as f:
                data = json.load(f)
                # Handle case where file might be empty or invalid
                if not data:
                    return []
                
                # Convert dict back to User objects with maximum backward compatibility
                users = []
                for user_data in data:
                    try:
                        # Try to create User with the data as-is
                        user = User(**user_data)
                    except TypeError:
                        # If that fails, create with minimal fields and let __post_init__ handle mode_parameters
                        user = User(
                            username=user_data['username'], 
                            password=user_data['password']
                        )
                    users.append(user)
                return users
        except (json.JSONDecodeError, Exception) as e:
            print(f"Warning: Could not load users file: {e}")
            return []
    
    def save_users(self):
        try:
            with open(self.filename, 'w') as f:
                json.dump([user.__dict__ for user in self.users], f, indent=2)
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def register_user(self, username: str, password: str) -> tuple:
        """Register a new user. Returns (success, message) tuple."""
        if len(self.users) >= self.MAX_USERS:
            return False, "Maximum user limit reached"
        
        if any(user.username == username for user in self.users):
            return False, "Username already exists"
        
        self.users.append(User(username, password))
        self.save_users()
        return True, "User registered successfully"
    
    def authenticate(self, username: str, password: str) -> bool:
        return any(user.username == username and user.password == password 
                  for user in self.users)
    
    def delete_user(self, username: str) -> bool:
        """Delete a user by username. Returns success status."""
        user_to_delete = next((u for u in self.users if u.username == username), None)
        if user_to_delete:
            self.users.remove(user_to_delete)
            self.save_users()
            return True
        return False
    
    def get_user_count(self) -> int:
        """Get the current number of registered users"""
        return len(self.users)