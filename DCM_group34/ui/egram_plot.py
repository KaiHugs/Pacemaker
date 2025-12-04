from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.animation as animation
import time
from collections import deque

EGRAM_GAIN = 10000  # adjust until atrial/ventricular peaks match HeartView height


class EgramPlot:
    def __init__(self, parent, data_callback=None, max_points=1000):
        self.parent = parent
        self.data_callback = data_callback
        self.max_points = max_points
        
        # Data buffers
        self.timestamps = deque(maxlen=max_points)
        self.atrial_data = deque(maxlen=max_points)
        self.ventricular_data = deque(maxlen=max_points)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(10, 6), dpi=100)
        self.setup_plots()
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.draw()
        
        # Animation
        self.animation = None
        self.is_animating = False
        
        # Start time reference
        self.start_time = None
        
    def setup_plots(self):
        """Setup the atrial and ventricular subplots"""
        # Create subplots
        self.ax_atrial = self.fig.add_subplot(211)
        self.ax_ventricular = self.fig.add_subplot(212)
        
        # Set titles and labels
        self.ax_atrial.set_title('Atrial Electrogram', fontsize=12, fontweight='bold')
        self.ax_atrial.set_ylabel('Amplitude (mV)')
        self.ax_atrial.grid(True, alpha=0.3)
        
        self.ax_ventricular.set_title('Ventricular Electrogram', fontsize=12, fontweight='bold')
        self.ax_ventricular.set_ylabel('Amplitude (mV)')
        self.ax_ventricular.set_xlabel('Time (ms)')
        self.ax_ventricular.grid(True, alpha=0.3)
        
        # Initialize empty plots
        self.atrial_line, = self.ax_atrial.plot([], [], 'b-', linewidth=1.5, label='Atrial')
        self.ventricular_line, = self.ax_ventricular.plot([], [], 'r-', linewidth=1.5, label='Ventricular')
        
        # Add legends
        self.ax_atrial.legend()
        self.ax_ventricular.legend()
        
        # Set initial axis limits
        self.ax_atrial.set_xlim(0, 5000)
        self.ax_atrial.set_ylim(0, 7000)
        self.ax_ventricular.set_xlim(0, 5000)
        self.ax_ventricular.set_ylim(0, 7000)
        
        # Adjust layout
        self.fig.tight_layout()
    
    def add_data_point(self, atrial_signal: float, ventricular_signal: float):
        """Add new data point to the plot, scaled to match HeartView."""
        current_time = time.time()

        if not self.timestamps:
            self.start_time = current_time

        # Time in milliseconds, like HeartView
        relative_time_ms = (current_time - self.start_time) * 1000

        # Apply scaling so amplitude matches HeartView (e.g., ~5000 mV)
        atrial_scaled = atrial_signal * EGRAM_GAIN
        ventricular_scaled = ventricular_signal * EGRAM_GAIN

        self.timestamps.append(relative_time_ms)
        self.atrial_data.append(atrial_scaled)
        self.ventricular_data.append(ventricular_scaled)

            # ------------ NEW: Print values to terminal ------------
        print(
            f"t={relative_time_ms:.1f} ms | "
            f"Atrial(raw={atrial_signal:.4f}, scaled={-atrial_scaled:.2f}) | "
            f"Ventricular(raw={ventricular_signal:.4f}, scaled={-ventricular_scaled:.2f})"
        )

    
    def update_plot(self, frame):
        """Update the plot with new data"""
        if self.timestamps:
            # Convert deques to lists for plotting
            times = list(self.timestamps)
            atrial = list(self.atrial_data)
            ventricular = list(self.ventricular_data)
            
            # Update plot data
            self.atrial_line.set_data(times, atrial)
            self.ventricular_line.set_data(times, ventricular)
            
            # Adjust x-axis limits to show last 10 seconds
            if times:
                current_time = times[-1]
                x_min = max(0, current_time - 5000)
                x_max = current_time + 50 # small offset to avoid cutting off last point
                
                self.ax_atrial.set_xlim(x_min, x_max)
                self.ax_ventricular.set_xlim(x_min, x_max)
            
        # Fixed y-axis from 0 to 7000
        self.ax_atrial.set_ylim(0, 7000)
        self.ax_ventricular.set_ylim(0, 7000)

        
        return self.atrial_line, self.ventricular_line
    
    def start_animation(self):
        """Start the real-time animation"""
        if not self.is_animating:
            self.animation = animation.FuncAnimation(
                self.fig, self.update_plot, interval=100, blit=True, cache_frame_data=False
            )
            self.is_animating = True
            self.canvas.draw()
    
    def stop_animation(self):
        """Stop the animation"""
        if self.animation:
            self.animation.event_source.stop()
            self.is_animating = False
    
    def clear_plot(self):
        """Clear all plot data"""
        self.timestamps.clear()
        self.atrial_data.clear()
        self.ventricular_data.clear()
        self.start_time = None
        
        # Reset plots
        self.atrial_line.set_data([], [])
        self.ventricular_line.set_data([], [])
        
        # Reset axis limits
        self.ax_atrial.set_xlim(0, 10)
        self.ax_atrial.set_ylim(-1, 1)
        self.ax_ventricular.set_xlim(0, 10)
        self.ax_ventricular.set_ylim(-1, 1)
        
        self.canvas.draw()
    
    def get_widget(self):
        """Return the canvas widget for packing"""
        return self.canvas.get_tk_widget()
    
    def save_plot(self, filename: str):
        """Save the current plot to file"""
        self.fig.savefig(filename, dpi=300, bbox_inches='tight')