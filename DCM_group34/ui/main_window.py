import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from services.pacemaker_service import PacemakerService
from models.pacing_mode import PacingMode, PacemakerParameters
from ui.egram_plot import EgramPlot
import threading
import time

class MainWindow:
    def __init__(self, root, username, user_service):
        self.root = root
        self.username = username
        self.user_service = user_service
        
        # Initialize pacemaker service with current user
        current_user = user_service.get_current_user()
        self.pacemaker_service = PacemakerService(current_user)
        
        # Auto-connect to pacemaker
        self.auto_connect_to_pacemaker()
        
        # Create style for buttons
        self.setup_styles()
        self.setup_ui()
    
    def auto_connect_to_pacemaker(self):
        """Attempt to auto-connect to pacemaker on startup"""
        def connect_thread():
            success = self.pacemaker_service.connect_to_pacemaker()
            if success:
                print("DEBUG: Auto-connected to pacemaker")
            else:
                print("DEBUG: Auto-connect failed, will retry automatically")
        
        # Run connection in separate thread to avoid blocking UI
        threading.Thread(target=connect_thread, daemon=True).start()
    
    def setup_styles(self):
        """Setup custom styles for buttons"""
        style = ttk.Style()
        style.configure("Danger.TButton", foreground="red")
        style.configure("Warning.TButton", foreground="orange")
        style.configure("Success.TButton", foreground="green")
    
    def setup_ui(self):
        # Configure root window
        self.root.title(f"Pacemaker DCM - Welcome {self.username}")
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.setup_dashboard_tab()
        self.setup_combined_parameters_tab()
        self.setup_egram_tab()
        
        # Start connection status monitoring
        self.monitor_connection_status()
    
    def monitor_connection_status(self):
        """Monitor and update connection status periodically"""
        def update_status():
            while True:
                try:
                    status = self.pacemaker_service.get_connection_status()
                    is_connected = status['connected']
                    
                    # Update UI in thread-safe manner
                    self.root.after(0, self.update_connection_display, is_connected)
                    
                    time.sleep(2)  # Check every 2 seconds
                except Exception as e:
                    print(f"Error monitoring connection: {e}")
                    time.sleep(5)
        
        threading.Thread(target=update_status, daemon=True).start()
    
    def update_connection_display(self, is_connected: bool):
        """Update connection status display in UI"""
        if hasattr(self, 'connection_status_var'):
            status_text = "Connected ✓" if is_connected else "Disconnected ✗"
            self.connection_status_var.set(f"Pacemaker: {status_text}")
        
        if hasattr(self, 'battery_status_var'):
            battery_text = "85% - Good" if is_connected else "N/A - Disconnected"
            self.battery_status_var.set(battery_text)
    
    def setup_dashboard_tab(self):
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="Dashboard")
        
        # Connection status
        connection_frame = ttk.LabelFrame(dashboard_frame, text="Pacemaker Connection", padding=10)
        connection_frame.pack(fill="x", pady=5)
        
        self.connection_status_var = tk.StringVar(value="Pacemaker: Checking...")
        ttk.Label(connection_frame, textvariable=self.connection_status_var, 
                 font=("Arial", 10, "bold")).pack()
        
        # Connection controls
        connection_controls = ttk.Frame(connection_frame)
        connection_controls.pack(fill="x", pady=5)
        
        ttk.Button(connection_controls, text="Reconnect", 
                  command=self.reconnect_pacemaker).pack(side="left", padx=5)
        ttk.Button(connection_controls, text="Disconnect", 
                  command=self.disconnect_pacemaker).pack(side="left", padx=5)
        
        # Battery status
        battery_frame = ttk.LabelFrame(dashboard_frame, text="Battery Status", padding=10)
        battery_frame.pack(fill="x", pady=5)
        
        self.battery_status_var = tk.StringVar(value="Checking...")
        ttk.Label(battery_frame, textvariable=self.battery_status_var).pack()
        
        # Current status
        status_frame = ttk.LabelFrame(dashboard_frame, text="Current Status", padding=10)
        status_frame.pack(fill="x", pady=5)
        
        self.current_mode_var = tk.StringVar(value=f"Mode: {self.pacemaker_service.current_mode.value}")
        ttk.Label(status_frame, textvariable=self.current_mode_var).pack(anchor="w")
        
        self.pacing_status_var = tk.StringVar(value="Pacing: Stopped")
        ttk.Label(status_frame, textvariable=self.pacing_status_var).pack(anchor="w")
        
        # Display relevant parameters for current mode
        self.param_labels = {}
        if self.pacemaker_service.current_mode != PacingMode.OFF:
            mode_params = self.pacemaker_service.parameters.get_parameters_for_mode(
                self.pacemaker_service.current_mode.value
            )
            for param_name, value in mode_params.items():
                label_var = tk.StringVar(value=f"{param_name}: {value}")
                label = ttk.Label(status_frame, textvariable=label_var)
                label.pack(anchor="w")
                self.param_labels[param_name] = label_var
        
        # Pacing controls
        pacing_frame = ttk.LabelFrame(dashboard_frame, text="Pacing Controls", padding=10)
        pacing_frame.pack(fill="x", pady=5)
        
        pacing_controls = ttk.Frame(pacing_frame)
        pacing_controls.pack(fill="x")
        
        ttk.Button(pacing_controls, text="Start Pacing", 
                  command=self.start_pacing, style="Success.TButton").pack(side="left", padx=5)
        ttk.Button(pacing_controls, text="Stop Pacing", 
                  command=self.stop_pacing, style="Danger.TButton").pack(side="left", padx=5)
        ttk.Button(pacing_controls, text="Verify Parameters", 
                  command=self.verify_parameters).pack(side="left", padx=5)
        
        # User Account Management Section
        account_frame = ttk.LabelFrame(dashboard_frame, text="Account Management", padding=10)
        account_frame.pack(fill="x", pady=5)
        
        # User info
        user_info_frame = ttk.Frame(account_frame)
        user_info_frame.pack(fill="x", pady=5)
        
        ttk.Label(user_info_frame, text=f"Logged in as: {self.username}", 
                  font=("Arial", 10, "bold")).pack(anchor="w")
        
        user_count = self.user_service.user_manager.get_user_count()
        ttk.Label(user_info_frame, text=f"Total users: {user_count}/10").pack(anchor="w")
        
        # Account buttons
        button_frame = ttk.Frame(account_frame)
        button_frame.pack(fill="x", pady=5)
        
        ttk.Button(
            button_frame, 
            text="Sign Out", 
            command=self.sign_out,
            width=15
        ).pack(side="left", padx=5)
        
        ttk.Button(
            button_frame, 
            text="Delete Account", 
            command=self.delete_account,
            style="Danger.TButton",
            width=15
        ).pack(side="left", padx=5)
        
        # Reset button section
        reset_frame = ttk.LabelFrame(dashboard_frame, text="System Reset", padding=10)
        reset_frame.pack(fill="x", pady=5)
        
        ttk.Button(
            reset_frame, 
            text="Reset All User Data", 
            command=self.reset_all_user_data,
            style="Warning.TButton"
        ).pack(pady=5)
        
        ttk.Label(
            reset_frame, 
            text="Warning: This will reset all parameters and modes to default values for the current user.",
            font=("Arial", 8),
            foreground="orange"
        ).pack()
    
    def setup_combined_parameters_tab(self):
        """Combined tab for pacing mode selection and parameter configuration"""
        combined_frame = ttk.Frame(self.notebook)
        self.notebook.add(combined_frame, text="Parameters & Modes")
        
        # Pacing Mode Selection Section
        mode_frame = ttk.LabelFrame(combined_frame, text="Pacing Mode Selection", padding=10)
        mode_frame.pack(fill="x", pady=10, padx=10)
        
        ttk.Label(mode_frame, text="Select Pacing Mode:").pack(anchor="w")
        
        # Dropdown for all pacing modes including Off
        self.mode_selection_var = tk.StringVar(value=self.pacemaker_service.current_mode.value)
        mode_dropdown = ttk.Combobox(
            mode_frame, 
            textvariable=self.mode_selection_var,
            values=[mode.value for mode in PacingMode],
            state="readonly",
            width=20
        )
        mode_dropdown.pack(anchor="w", pady=5)
        mode_dropdown.bind('<<ComboboxSelected>>', self.on_mode_changed)
        
        # Mode descriptions
        mode_descriptions = {
            "Off": "Pacemaker Off",
            "AOO": "Asynchronous Atrial Pacing",
            "VOO": "Asynchronous Ventricular Pacing", 
            "AAI": "Atrial Inhibited Pacing",
            "VVI": "Ventricular Inhibited Pacing",
            "AOOR": "Atrial Pacing with Rate Response",
            "VOOR": "Ventricular Pacing with Rate Response",
            "AAIR": "Atrial Inhibited Pacing with Rate Response",
            "VVIR": "Ventricular Inhibited Pacing with Rate Response",
            "DDD": "Universal Dual Chamber Pacing",
            "DDDR": "Universal Dual Chamber Pacing with Rate Response"
        }
        
        self.mode_desc_var = tk.StringVar(value=mode_descriptions[self.mode_selection_var.get()])
        ttk.Label(mode_frame, textvariable=self.mode_desc_var, font=("Arial", 9, "italic")).pack(anchor="w")
        
        # Parameters Configuration Section - Use a Frame that we can update
        self.params_container = ttk.Frame(combined_frame)
        self.params_container.pack(fill="both", expand=True, pady=10, padx=10)
        
        # Initialize parameter inputs for current mode
        self.setup_parameter_inputs()
    
    def create_slider_widget(self, parent, param_name, current_value, allowed_values, unit, nominal, tolerance):
        """Create a slider widget for parameter input"""
        param_frame = ttk.Frame(parent)
        param_frame.pack(fill="x", pady=8, padx=5)
        
        # Parameter name and current value display
        header_frame = ttk.Frame(param_frame)
        header_frame.pack(fill="x")
        
        tolerance_text = f" (Tol: {tolerance[0]}{tolerance[1]})" if tolerance[0] else ""
        name_label = ttk.Label(header_frame, text=f"{param_name}:", font=("Arial", 10, "bold"))
        name_label.pack(side="left")
        
        self.value_vars[param_name] = tk.StringVar(value=f"{current_value} {unit}")
        value_label = ttk.Label(header_frame, textvariable=self.value_vars[param_name], 
                               font=("Arial", 10), foreground="blue")
        value_label.pack(side="right")
        
        # Info label with nominal value and tolerance
        info_text = f"Nominal: {nominal}{unit}{tolerance_text}"
        info_label = ttk.Label(param_frame, text=info_text, font=("Arial", 8), foreground="gray")
        info_label.pack(anchor="w")
        
        # Create slider
        slider_frame = ttk.Frame(param_frame)
        slider_frame.pack(fill="x", pady=5)
        
        # Convert allowed values to numeric range for slider
        if isinstance(allowed_values[0], str):
            # For string parameters, use the index as slider value
            numeric_values = list(range(len(allowed_values)))
            current_index = allowed_values.index(str(current_value)) if str(current_value) in allowed_values else 0
        else:
            # For numeric parameters, use the actual values
            numeric_values = allowed_values
            current_index = numeric_values.index(current_value) if current_value in numeric_values else 0
        
        # Create slider variable
        slider_var = tk.DoubleVar(value=current_index)
        self.slider_vars[param_name] = slider_var
        
        # Min value label
        min_label = ttk.Label(slider_frame, text=str(allowed_values[0]), font=("Arial", 8))
        min_label.pack(side="left")
        
        # Slider
        slider = ttk.Scale(
            slider_frame,
            from_=0,
            to=len(allowed_values) - 1,
            variable=slider_var,
            orient="horizontal",
            length=400
        )
        slider.pack(side="left", fill="x", expand=True, padx=10)
        
        # Max value label
        max_label = ttk.Label(slider_frame, text=str(allowed_values[-1]), font=("Arial", 8))
        max_label.pack(side="right")
        
        # Update value display when slider moves
        def update_display(*args):
            index = int(slider_var.get())
            if 0 <= index < len(allowed_values):
                value = allowed_values[index]
                self.value_vars[param_name].set(f"{value} {unit}")
        
        slider_var.trace_add("write", update_display)
        
        return slider_var
    
    def setup_parameter_inputs(self):
        """Setup parameter input fields with sliders for the current mode"""
        # Clear existing parameter inputs
        for widget in self.params_container.winfo_children():
            widget.destroy()
        
        current_mode = self.pacemaker_service.current_mode.value
        
        # Create a new label frame for parameters
        params_frame = ttk.LabelFrame(self.params_container, text="Parameter Configuration", padding=10)
        params_frame.pack(fill="both", expand=True)
        
        if current_mode == "Off":
            ttk.Label(params_frame, text="No parameters available in Off mode", 
                    font=("Arial", 10)).pack(expand=True, pady=20)
            return
        
        # Get parameters for current mode
        param_names = PacemakerParameters.get_parameters_for_mode_display(current_mode)
        self.slider_vars = {}
        self.value_vars = {}
        
        # Create a frame for the parameters with scrollbar
        param_scroll_frame = ttk.Frame(params_frame)
        param_scroll_frame.pack(fill="both", expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(param_scroll_frame, height=400)  # Set a fixed height for scroll area
        scrollbar = ttk.Scrollbar(param_scroll_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create parameter sliders
        for param_name in param_names:
            config = PacemakerParameters.get_parameter_config(param_name)
            allowed_values = config['range']
            unit = config['unit']
            nominal = config['nominal']
            tolerance = config['tolerance']
            
            # Get current value
            param_key = param_name.lower().replace(' ', '_')
            current_value = getattr(self.pacemaker_service.parameters, param_key)
            
            # Create slider widget
            slider_var = self.create_slider_widget(
                scrollable_frame, param_name, current_value, allowed_values, unit, nominal, tolerance
            )
            self.slider_vars[param_name] = slider_var
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ttk.Frame(params_frame)
        button_frame.pack(fill="x", pady=10)
        
        ttk.Button(button_frame, text="Update Parameters", 
                command=self.update_parameters).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Send to Pacemaker", 
                command=self.send_to_pacemaker).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Reset to Default", 
                command=self.reset_parameters).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Debug Print", 
                command=self.pacemaker_service.debug_print_all_parameters).pack(side="left", padx=5)
    
    def setup_egram_tab(self):
        """Setup the egram tab with real-time matplotlib plot"""
        egram_frame = ttk.Frame(self.notebook)
        self.notebook.add(egram_frame, text="Egram")
        
        # Egram display area
        egram_display_frame = ttk.LabelFrame(egram_frame, text="Electrogram Display", padding=10)
        egram_display_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create matplotlib egram plot
        self.egram_plot = EgramPlot(egram_display_frame)
        egram_plot_widget = self.egram_plot.get_widget()
        egram_plot_widget.pack(fill="both", expand=True, pady=10)
        
        # Egram controls
        control_frame = ttk.Frame(egram_display_frame)
        control_frame.pack(fill="x", pady=10)
        
        self.egram_monitoring_var = tk.BooleanVar(value=False)
        
        ttk.Button(control_frame, text="Start Egram Monitoring", 
                command=self.start_egram_monitoring).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Stop Egram Monitoring", 
                command=self.stop_egram_monitoring).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Clear Plot", 
                command=self.clear_egram_plot).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Save Plot", 
                command=self.save_egram_plot).pack(side="left", padx=5)
        
        # Status indicator
        self.egram_status_var = tk.StringVar(value="Egram: Not Monitoring")
        ttk.Label(control_frame, textvariable=self.egram_status_var).pack(side="left", padx=20)
        
        # Data statistics
        stats_frame = ttk.Frame(egram_display_frame)
        stats_frame.pack(fill="x", pady=5)
        
        self.egram_stats_var = tk.StringVar(value="Data Points: 0")
        ttk.Label(stats_frame, textvariable=self.egram_stats_var, 
                font=("Arial", 9)).pack(side="left")
        
        self.latest_data_var = tk.StringVar(value="Latest: A: -- mV, V: -- mV")
        ttk.Label(stats_frame, textvariable=self.latest_data_var, 
                font=("Arial", 9)).pack(side="right")

    def clear_egram_plot(self):
        """Clear the egram plot"""
        self.egram_plot.clear_plot()
        self.egram_stats_var.set("Data Points: 0")
        self.latest_data_var.set("Latest: A: -- mV, V: -- mV")

    def save_egram_plot(self):
        """Save the egram plot to file"""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            try:
                self.egram_plot.save_plot(filename)
                messagebox.showinfo("Save Plot", f"Plot saved to {filename}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save plot: {e}")

    # Update the update_egram_display method:
    def update_egram_display(self, atrial_signal: float, ventricular_signal: float):
        """Update egram display with new data"""
        def update_ui():
            # Add data to plot
            self.egram_plot.add_data_point(atrial_signal, ventricular_signal)
            
            # Update statistics
            data_points = len(self.egram_plot.timestamps)
            self.egram_stats_var.set(f"Data Points: {data_points}")
            self.latest_data_var.set(f"Latest: A: {atrial_signal:.2f} mV, V: {ventricular_signal:.2f} mV")
        
        # Schedule UI update in main thread
        self.root.after(0, update_ui)
    
    def start_egram_monitoring(self):
        """Start real-time egram monitoring"""
        success = self.pacemaker_service.start_egram_monitoring(self.update_egram_display)
        if success:
            self.egram_monitoring_var.set(True)
            self.egram_status_var.set("Egram: Monitoring ✓")
            self.egram_plot.start_animation()
            messagebox.showinfo("Egram", "Started egram monitoring")
        else:
            messagebox.showerror("Egram", "Failed to start egram monitoring. Check pacemaker connection.")
    
    def stop_egram_monitoring(self):
        """Stop egram monitoring"""
        self.pacemaker_service.stop_egram_monitoring()
        self.egram_monitoring_var.set(False)
        self.egram_status_var.set("Egram: Not Monitoring")
        self.egram_plot.stop_animation()
        messagebox.showinfo("Egram", "Stopped egram monitoring")
    
    def reconnect_pacemaker(self):
        """Reconnect to pacemaker"""
        success = self.pacemaker_service.connect_to_pacemaker()
        if success:
            messagebox.showinfo("Connection", "Successfully connected to pacemaker")
        else:
            messagebox.showerror("Connection", "Failed to connect to pacemaker")
    
    def disconnect_pacemaker(self):
        """Disconnect from pacemaker"""
        self.pacemaker_service.disconnect_from_pacemaker()
        messagebox.showinfo("Connection", "Disconnected from pacemaker")
    
    def start_pacing(self):
        """Start pacing with current parameters"""
        success = self.pacemaker_service.start_pacing()
        if success:
            self.pacing_status_var.set("Pacing: Active ✓")
            messagebox.showinfo("Pacing", "Started pacing")
        else:
            messagebox.showerror("Pacing", "Failed to start pacing. Check pacemaker connection and mode.")
    
    def stop_pacing(self):
        """Stop pacing"""
        success = self.pacemaker_service.stop_pacing()
        if success:
            self.pacing_status_var.set("Pacing: Stopped")
            messagebox.showinfo("Pacing", "Stopped pacing")
        else:
            messagebox.showerror("Pacing", "Failed to stop pacing")
    
    def verify_parameters(self):
        """Verify parameters on pacemaker"""
        success = self.pacemaker_service.verify_parameters_on_pacemaker()
        if success:
            messagebox.showinfo("Verification", "Parameters verified successfully ✓")
        else:
            messagebox.showerror("Verification", "Parameter verification failed")
    
    def send_to_pacemaker(self):
        """Send current parameters to pacemaker"""
        # First update parameters from UI
        self.update_parameters()
        
        # Then send to pacemaker
        if self.pacemaker_service.current_mode != PacingMode.OFF:
            success = self.pacemaker_service.start_pacing()
            if success:
                messagebox.showinfo("Pacemaker", "Parameters sent to pacemaker successfully")
            else:
                messagebox.showerror("Pacemaker", "Failed to send parameters to pacemaker")
        else:
            messagebox.showinfo("Pacemaker", "No parameters to send in Off mode")
    
    def on_mode_changed(self, event):
        """Handle pacing mode change from dropdown"""
        mode_str = self.mode_selection_var.get()
        mode_descriptions = {
            "Off": "Pacemaker Off",
            "AOO": "Asynchronous Atrial Pacing",
            "VOO": "Asynchronous Ventricular Pacing", 
            "AAI": "Atrial Inhibited Pacing",
            "VVI": "Ventricular Inhibited Pacing",
            "AOOR": "Atrial Pacing with Rate Response",
            "VOOR": "Ventricular Pacing with Rate Response",
            "AAIR": "Atrial Inhibited Pacing with Rate Response",
            "VVIR": "Ventricular Inhibited Pacing with Rate Response",
            "DDD": "Universal Dual Chamber Pacing",
            "DDDR": "Universal Dual Chamber Pacing with Rate Response"
        }
        
        # Update mode description
        self.mode_desc_var.set(mode_descriptions[mode_str])
        
        # Convert string to PacingMode enum and change mode
        try:
            new_mode = PacingMode(mode_str)
            self.pacemaker_service.set_pacing_mode(new_mode)
            
            # Refresh the parameter inputs for the new mode
            self.setup_parameter_inputs()
            
            self.update_dashboard_display()
            # Save user data
            self.user_service.save_current_user()
            messagebox.showinfo("Mode Changed", f"Pacing mode set to {mode_str}")
        except ValueError:
            messagebox.showerror("Error", f"Invalid pacing mode: {mode_str}")
    
    def update_parameters(self):
        """Update parameters for current mode from slider values"""
        if self.pacemaker_service.current_mode == PacingMode.OFF:
            messagebox.showinfo("Info", "No parameters to update in Off mode")
            return
        
        # Update parameter values from sliders
        for param_name, slider_var in self.slider_vars.items():
            param_key = param_name.lower().replace(' ', '_')
            config = PacemakerParameters.get_parameter_config(param_name)
            allowed_values = config['range']
            
            # Get value from slider position
            index = int(slider_var.get())
            if 0 <= index < len(allowed_values):
                value = allowed_values[index]
                
                # Convert to appropriate type
                current_value = getattr(self.pacemaker_service.parameters, param_key)
                if isinstance(current_value, int):
                    value = int(float(value)) if isinstance(value, (int, float)) else current_value
                elif isinstance(current_value, float):
                    value = float(value) if isinstance(value, (int, float)) else current_value
                
                setattr(self.pacemaker_service.parameters, param_key, value)
        
        # Validate parameters
        errors = self.pacemaker_service.parameters.validate_parameters(
            self.pacemaker_service.current_mode.value
        )
        
        if errors:
            error_msg = "\n".join([f"{param}: {error}" for param, error in errors.items()])
            messagebox.showerror("Validation Error", error_msg)
        else:
            self.pacemaker_service.save_current_parameters()
            self.user_service.save_current_user()
            self.update_dashboard_display()
            messagebox.showinfo("Success", 
                              f"Parameters updated for {self.pacemaker_service.current_mode.value} mode")
    
    def reset_parameters(self):
        """Reset current mode's parameters to defaults"""
        if self.pacemaker_service.current_mode == PacingMode.OFF:
            messagebox.showinfo("Info", "No parameters to reset in Off mode")
            return
        
        self.pacemaker_service.reset_to_defaults()
        self.refresh_parameter_display()
        self.user_service.save_current_user()
        self.update_dashboard_display()
        messagebox.showinfo("Success", 
                          f"Parameters reset to defaults for {self.pacemaker_service.current_mode.value} mode")
    
    def refresh_parameter_display(self):
        """Refresh the parameter sliders with current values"""
        if hasattr(self, 'slider_vars'):
            for param_name, slider_var in self.slider_vars.items():
                param_key = param_name.lower().replace(' ', '_')
                current_value = getattr(self.pacemaker_service.parameters, param_key)
                config = PacemakerParameters.get_parameter_config(param_name)
                allowed_values = config['range']
                
                # Find index of current value
                if current_value in allowed_values:
                    index = allowed_values.index(current_value)
                    slider_var.set(index)
                elif str(current_value) in allowed_values:
                    index = allowed_values.index(str(current_value))
                    slider_var.set(index)
    
    def update_dashboard_display(self):
        """Update the dashboard with current parameter values"""
        self.current_mode_var.set(f"Mode: {self.pacemaker_service.current_mode.value}")
        
        # Update parameter labels
        if self.pacemaker_service.current_mode != PacingMode.OFF:
            mode_params = self.pacemaker_service.parameters.get_parameters_for_mode(
                self.pacemaker_service.current_mode.value
            )
            for param_name, label_var in self.param_labels.items():
                if param_name in mode_params:
                    label_var.set(f"{param_name}: {mode_params[param_name]}")
    
    def reset_all_user_data(self):
        """Reset all parameters and modes for the current user"""
        if messagebox.askyesno(
            "Confirm Reset", 
            "Are you sure you want to reset ALL parameters and modes to default values?\n\nThis action cannot be undone."
        ):
            success = self.pacemaker_service.reset_all_user_data()
            if success:
                self.user_service.save_current_user()
                self.refresh_parameter_display()
                self.update_dashboard_display()
                self.mode_selection_var.set("Off")
                self.mode_desc_var.set("Pacemaker Off")
                messagebox.showinfo("Reset Complete", "All user data has been reset to default values.")
            else:
                messagebox.showerror("Reset Failed", "Failed to reset user data.")
    
    def sign_out(self):
        """Sign out and return to login screen"""
        if messagebox.askyesno("Sign Out", "Are you sure you want to sign out?"):
            # Stop pacing and monitoring
            self.pacemaker_service.stop_pacing()
            self.pacemaker_service.stop_egram_monitoring()
            self.pacemaker_service.disconnect_from_pacemaker()
            
            # Clear current window
            for widget in self.root.winfo_children():
                widget.destroy()
            
            # Re-create login window
            from ui.login_window import LoginWindow
            LoginWindow(self.root)
    
    def delete_account(self):
        """Delete the current user account"""
        if messagebox.askyesno(
            "Delete Account", 
            f"WARNING: This will permanently delete user '{self.username}' and all associated data.\n\n"
            "This action cannot be undone!\n\n"
            "Are you absolutely sure you want to delete this account?"
        ):
            # Double confirmation for destructive operation
            if messagebox.askyesno(
                "Confirm Deletion",
                f"FINAL WARNING: You are about to delete user '{self.username}' permanently.\n\n"
                "Click YES to confirm account deletion."
            ):
                # Delete the user account
                success = self.user_service.delete_current_user()
                if success:
                    messagebox.showinfo("Account Deleted", "User account has been successfully deleted.")
                    # Return to login screen
                    self.sign_out()
                else:
                    messagebox.showerror("Deletion Failed", "Failed to delete user account.")