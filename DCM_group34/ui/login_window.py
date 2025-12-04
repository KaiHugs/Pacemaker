import tkinter as tk
from tkinter import messagebox
from services.user_service import UserService

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.user_service = UserService()
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True)
        
        # Welcome label
        tk.Label(main_frame, text="Pacemaker DCM System", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Login section
        login_frame = tk.LabelFrame(main_frame, text="Login", padx=10, pady=10)
        login_frame.pack(fill="x", pady=10)
        
        tk.Label(login_frame, text="Username:").grid(row=0, column=0, sticky="w")
        self.username_entry = tk.Entry(login_frame, width=20)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky="w")
        self.password_entry = tk.Entry(login_frame, show="*", width=20)
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Button(login_frame, text="Login", 
                 command=self.login).grid(row=2, column=1, sticky="e", pady=5)
        
        # Registration section
        register_frame = tk.LabelFrame(main_frame, text="Register New User", padx=10, pady=10)
        register_frame.pack(fill="x", pady=10)
        
        tk.Label(register_frame, text="New Username:").grid(row=0, column=0, sticky="w")
        self.new_username_entry = tk.Entry(register_frame, width=20)
        self.new_username_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(register_frame, text="New Password:").grid(row=1, column=0, sticky="w")
        self.new_password_entry = tk.Entry(register_frame, show="*", width=20)
        self.new_password_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Button(register_frame, text="Register", 
                 command=self.register).grid(row=2, column=1, sticky="e", pady=5)
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if self.user_service.authenticate(username, password):
            self.open_main_window(username)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
    
    def register(self):
        username = self.new_username_entry.get()
        password = self.new_password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Registration Failed", "Username and password cannot be empty")
            return
        
        success, message = self.user_service.register(username, password)
        if success:
            messagebox.showinfo("Success", "User registered successfully")
            self.new_username_entry.delete(0, tk.END)
            self.new_password_entry.delete(0, tk.END)
        else:
            if "maximum" in message.lower():
                messagebox.showerror("Registration Failed", "Maximum user limit reached (10 users maximum)")
            elif "exists" in message.lower():
                messagebox.showerror("Registration Failed", "Username already exists")
            else:
                messagebox.showerror("Registration Failed", message)
    
    def open_main_window(self, username):
        # Clear current window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Pass the user service to MainWindow to access current user
        from ui.main_window import MainWindow
        MainWindow(self.root, username, self.user_service)

    def clear_and_reset(self):
        """Clear the window and reset for new login"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        # Re-setup the UI
        self.setup_ui()