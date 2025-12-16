import psutil
import time
import tkinter as tk
from tkinter import messagebox
import threading
import sys
import ctypes

class SpeedMeterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Speed Meter")
        
        # Remove window decorations (title bar)
        self.root.overrideredirect(True)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Position at bottom-right of screen (taskbar area)
        window_width = 210
        window_height = 35
        x_position = screen_width - window_width - 300  # 250px from right edge (for system tray)
        y_position = screen_height - window_height - 10  # 40px from bottom (above taskbar)
        
        self.root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.root.resizable(False, False)
        self.root.attributes('-topmost', True)
        self.root.attributes('-toolwindow', True)  # Prevent taskbar interaction
        
        # Make background transparent
        self.root.config(bg='grey15')
        self.root.attributes('-transparentcolor', 'grey15')
        
        # Keep window always visible using Windows API
        self.root.after(100, self.make_click_through)
        
        # Make window draggable
        self.root.bind('<Button-1>', self.start_move)
        self.root.bind('<B1-Motion>', self.on_move)
        self.root.bind('<Double-Button-1>', self.on_double_click)
        
        # Variables for network stats
        self.running = True
        self.net_stat = psutil.net_io_counters()
        self.bytes_sent = self.net_stat.bytes_sent
        self.bytes_recv = self.net_stat.bytes_recv
        
        # Configure style
        self.setup_ui()
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self.monitor_speed, daemon=True)
        self.monitor_thread.start()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container with transparent background
        main_frame = tk.Frame(self.root, bg="grey15", padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Combined speed display with transparent background
        self.speed_label = tk.Label(main_frame, text="↓ 0.00 KB/s  ↑ 0.00 KB/s", 
                                   font=("Consolas", 10, "bold"), 
                                   bg="grey15", fg="#00FF00", anchor="w")
        self.speed_label.pack(fill=tk.X)
        
        # Bind to main_frame for dragging
        main_frame.bind('<Button-1>', self.start_move)
        main_frame.bind('<B1-Motion>', self.on_move)
        main_frame.bind('<Double-Button-1>', self.on_double_click)
        
        # Bind to label as well
        self.speed_label.bind('<Button-1>', self.start_move)
        self.speed_label.bind('<B1-Motion>', self.on_move)
        self.speed_label.bind('<Double-Button-1>', self.on_double_click)
    
    def make_click_through(self):
        """Make window stay on top and visible always"""
        try:
            # Get window handle
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            
            # Set window as layered and always on top
            GWL_EXSTYLE = -20
            WS_EX_LAYERED = 0x00080000
            WS_EX_TRANSPARENT = 0x00000020
            WS_EX_TOOLWINDOW = 0x00000080
            WS_EX_TOPMOST = 0x00000008
            
            # Get current style
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            
            # Add styles to keep visible without click-through initially
            new_style = style | WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_TOPMOST
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_style)
            
            # Force window to top
            HWND_TOPMOST = -1
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_SHOWWINDOW = 0x0040
            ctypes.windll.user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, 
                                             SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
            
            # Keep refreshing to stay visible
            self.root.after(100, self.keep_visible)
        except Exception as e:
            print(f"Error setting window style: {e}")
    
    def keep_visible(self):
        """Periodically ensure window stays visible"""
        try:
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.after(500, self.keep_visible)
        except:
            pass
    
    def format_speed(self, bytes_per_sec):
        """Format speed in human-readable format"""
        if bytes_per_sec >= 1024 * 1024:  # >= 1 MB/s
            return f"{bytes_per_sec / (1024 * 1024):.2f} MB/s"
        elif bytes_per_sec >= 1024:  # >= 1 KB/s
            return f"{bytes_per_sec / 1024:.2f} KB/s"
        else:
            return f"{bytes_per_sec:.2f} B/s"
    
    def monitor_speed(self):
        """Monitor network speed in background thread"""
        while self.running:
            try:
                time.sleep(1)
                
                # Get current network stats
                net_stat = psutil.net_io_counters()
                new_bytes_sent = net_stat.bytes_sent
                new_bytes_recv = net_stat.bytes_recv
                
                # Calculate speed
                upload_speed = new_bytes_sent - self.bytes_sent
                download_speed = new_bytes_recv - self.bytes_recv
                
                # Update for next iteration
                self.bytes_sent = new_bytes_sent
                self.bytes_recv = new_bytes_recv
                
                # Update UI in main thread
                self.root.after(0, self.update_ui, download_speed, upload_speed)
                
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(1)
    
    def update_ui(self, download_speed, upload_speed):
        """Update UI with new speed data"""
        try:
            self.speed_label.config(text=f"↓ {self.format_speed(download_speed)}  ↑ {self.format_speed(upload_speed)}")
        except:
            pass
    
    def start_move(self, event):
        """Start moving the window"""
        self.x = event.x
        self.y = event.y
    
    def on_move(self, event):
        """Move the window"""
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")
    
    def on_double_click(self, event):
        """Double click to close"""
        if tk.messagebox.askyesno("Close", "Close Speed Meter?"):
            self.on_closing()
    
    def on_closing(self):
        """Handle window close event"""
        self.running = False
        self.root.quit()
        self.root.destroy()
        sys.exit()

def main():
    root = tk.Tk()
    app = SpeedMeterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
