import tkinter as tk
from ui.login_window import LoginWindow

def main():
    root = tk.Tk()
    root.title("Pacemaker DCM System")
    root.geometry("800x600")
    
    login_window = LoginWindow(root)
    
    root.mainloop()

if __name__ == "__main__":
    main()