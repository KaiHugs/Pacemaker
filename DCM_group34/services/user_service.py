from models.user import UserManager, User  # Import User class

class UserService:
    def __init__(self):
        self.user_manager = UserManager()
        self.current_user = None
    
    def register(self, username: str, password: str) -> tuple:
        """Register a new user. Returns (success, message) tuple."""
        # Use the user_manager's register_user method
        return self.user_manager.register_user(username, password)
    
    def authenticate(self, username: str, password: str) -> bool:
        if self.user_manager.authenticate(username, password):
            # Set the current user upon successful authentication
            user = next((u for u in self.user_manager.users if u.username == username), None)
            self.current_user = user
            return True
        return False
    
    def get_current_user(self):
        """Get the currently logged in user"""
        return self.current_user
    
    def save_current_user(self):
        """Save the current user's data"""
        if self.current_user:
            self.user_manager.save_users()
    
    def delete_current_user(self) -> bool:
        """Delete the current user account. Returns success status."""
        if self.current_user and self.current_user in self.user_manager.users:
            self.user_manager.users.remove(self.current_user)
            self.user_manager.save_users()
            self.current_user = None
            return True
        return False
    
    def sign_out(self):
        """Sign out the current user"""
        self.current_user = None