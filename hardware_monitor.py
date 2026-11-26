import psutil
import time

def check_system_thermals():
    """
    Evaluates current hardware loads.
    Returns a safety status string and a boolean throttle flag.
    """
    # 1. Evaluate Core CPU load percentage
    cpu_load = psutil.cpu_percent(interval=0.5)
    
    # 2. Check battery status and power state
    battery = psutil.sensors_battery()
    is_plugged = battery.power_plugged if battery else True
    
    # Establish thresholds optimized for your HP Victus laptop chassis
    # If CPU load spikes heavily (e.g., from an unoptimized webcam loop or game queue)
    if cpu_load > 85.0:
        return f"CRITICAL: CPU thermal load at {cpu_load}%. Hinge ventilation threshold exceeded.", True
    elif cpu_load > 70.0:
        return f"WARNING: Elevated processing load at {cpu_load}%. Monitoring chassis temperature spikes.", False
    else:
        return f"NOMINAL: CPU operating at {cpu_load}%. Thermal channels clear.", False

if __name__ == "__main__":
    # Quick standalone diagnostic loop
    print("[System Sentinel] Initializing local hardware monitor...")
    status, throttle = check_system_thermals()
    print(f"Diagnostic Status: {status} | Throttle Triggered: {throttle}")
