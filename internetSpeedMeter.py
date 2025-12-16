import psutil
import time
import os
from datetime import datetime

def format_speed(bytes_per_sec):
    """Format speed in human-readable format"""
    if bytes_per_sec >= 1024 * 1024:  # >= 1 MB/s
        return f"{bytes_per_sec / (1024 * 1024):6.2f} MB/s"
    elif bytes_per_sec >= 1024:  # >= 1 KB/s
        return f"{bytes_per_sec / 1024:6.2f} KB/s"
    else:
        return f"{bytes_per_sec:6.2f} B/s "

def get_network_speed():
    """Monitor and display network speed in real-time"""
    
    # Get initial network stats
    net_stat = psutil.net_io_counters()
    bytes_sent = net_stat.bytes_sent
    bytes_recv = net_stat.bytes_recv
    
    print("\n" + "="*60)
    print("           INTERNET SPEED METER - Running")
    print("="*60)
    print("Minimize this window to keep it running in background")
    print("Press Ctrl+C to stop")
    print("="*60 + "\n")
    
    while True:
        try:
            # Wait for 1 second
            time.sleep(1)
            
            # Get current network stats
            net_stat = psutil.net_io_counters()
            new_bytes_sent = net_stat.bytes_sent
            new_bytes_recv = net_stat.bytes_recv
            
            # Calculate speed (bytes per second)
            upload_speed = new_bytes_sent - bytes_sent
            download_speed = new_bytes_recv - bytes_recv
            
            # Update for next iteration
            bytes_sent = new_bytes_sent
            bytes_recv = new_bytes_recv
            
            # Get current time
            current_time = datetime.now().strftime("%I:%M:%S %p")
            
            # Clear screen and display
            os.system('cls' if os.name == 'nt' else 'clear')
            
            # Display header
            print("\n" + "="*60)
            print("           INTERNET SPEED METER - Running")
            print("="*60)
            print(f"Time: {current_time}")
            print("-"*60)
            
            # Display speeds in table format
            print(f"  Download: {format_speed(download_speed)}")
            print(f"  Upload:   {format_speed(upload_speed)}")
            
            print("-"*60)
            
            # Total data transferred
            total_down = net_stat.bytes_recv / (1024 * 1024 * 1024)  # GB
            total_up = net_stat.bytes_sent / (1024 * 1024 * 1024)    # GB
            print(f"  Total Downloaded: {total_down:6.2f} GB")
            print(f"  Total Uploaded:   {total_up:6.2f} GB")
            
            print("="*60)
            print("Minimize this window to keep running | Press Ctrl+C to stop")
            print()
            
        except KeyboardInterrupt:
            print("\n\n" + "="*60)
            print("           Speed meter stopped.")
            print("="*60 + "\n")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    get_network_speed()
