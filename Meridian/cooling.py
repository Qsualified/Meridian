"""Single background renderer. NVIDIA GPU telemetry is read inside the same process."""
from contextlib import contextmanager
import atexit
import ctypes
import os
import threading
import time

nvml=ctypes.CDLL("nvml.dll")
device=ctypes.c_void_p()

def check_nvml(status):
    if status:
        raise RuntimeError(f"NVIDIA telemetry failed with code {status}")

check_nvml(nvml.nvmlInit_v2())
atexit.register(nvml.nvmlShutdown)
check_nvml(nvml.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(device)))

def gpu_temperature():
    value=ctypes.c_uint()
    check_nvml(nvml.nvmlDeviceGetTemperature(device,0,ctypes.byref(value)))
    return value.value

def before_frame(completed,batch,cool):
    temp=gpu_temperature()
    print("GPU",temp,"C | completed",completed,flush=True)
    if completed and completed%batch==0 and cool:
        print("Cooldown",cool,"seconds",flush=True)
        time.sleep(cool)
    wait_until_ready()

def wait_until_ready():
    # A second check after scene evaluation keeps a one-degree rebound
    # from aborting a resumable render that has yet to start the frame.
    started=time.monotonic()
    temp=gpu_temperature()
    if temp>57:
        print("Thermal pause",temp,"C",flush=True)
        while temp>57:
            if time.monotonic()-started>=300:
                raise RuntimeError("GPU did not cool to 57 C in five minutes. Resume after cooling.")
            time.sleep(2)
            temp=gpu_temperature()
        print("Resuming at",temp,"C",flush=True)
    return temp

@contextmanager
def watch_frame():
    # The thread never calls Blender. Its only emergency action ends this
    # background worker. A previous completed PNG is never edited in place.
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Thermal render jobs require background Blender")
    done=threading.Event()
    readings=[wait_until_ready()]
    def sample():
        while not done.wait(.25):
            temp=ctypes.c_uint()
            status=nvml.nvmlDeviceGetTemperature(device,0,ctypes.byref(temp))
            if status:
                print("Telemetry error",status,"stopping renderer",flush=True)
                os._exit(74)
            readings.append(temp.value)
            if temp.value>=72:
                print("Thermal stop at",temp.value,"C. Resume after cooling.",flush=True)
                os._exit(72)
    sensor=threading.Thread(target=sample,name='Meridian temperature')
    sensor.start()
    try:
        yield
    finally:
        done.set()
        sensor.join()
        readings.append(gpu_temperature())
        print(f"Frame GPU peak {max(readings)} C | end {readings[-1]} C | readings {len(readings)}",flush=True)
