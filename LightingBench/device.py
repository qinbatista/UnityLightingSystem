"""Read the active Apple GPU's whole-device utilization without elevated privileges."""
from ctypes import CDLL, c_void_p, c_int, c_uint, c_char_p, byref
from datetime import datetime, timezone
from pathlib import Path
import csv
import subprocess
import time


class GPU:
    def __init__(self):
        io = CDLL("/System/Library/Frameworks/IOKit.framework/IOKit")
        cf = CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        def fn(lib, name, ret, *args):
            func = getattr(lib, name)
            func.restype, func.argtypes = ret, list(args)
            return func
        matching = fn(io, "IOServiceMatching", c_void_p, c_char_p)
        get = fn(io, "IOServiceGetMatchingService", c_uint, c_uint, c_void_p)
        string = fn(cf, "CFStringCreateWithCString", c_void_p, c_void_p, c_char_p, c_uint)
        self.read = fn(io, "IORegistryEntryCreateCFProperty", c_void_p, c_uint, c_void_p, c_void_p, c_uint)
        self.get = fn(cf, "CFDictionaryGetValue", c_void_p, c_void_p, c_void_p)
        self.number = fn(cf, "CFNumberGetValue", c_int, c_void_p, c_int, c_void_p)
        self.release = fn(cf, "CFRelease", None, c_void_p)
        self.close_service = fn(io, "IOObjectRelease", c_int, c_uint)
        self.service = get(0, matching(b"IOAccelerator"))
        self.key = string(None, b"PerformanceStatistics", 0x08000100)
        self.load = string(None, b"Device Utilization %", 0x08000100)

    def sample(self):
        if not self.service:
            return None
        dictionary = self.read(self.service, self.key, None, 0)
        if not dictionary:
            return None
        try:
            prop = self.get(dictionary, self.load)
            value = c_int()
            if prop and self.number(prop, 3, byref(value)) and 0 <= value.value <= 100:
                return value.value
        finally:
            self.release(dictionary)
        return None

    def close(self):
        self.release(self.key)
        self.release(self.load)
        if self.service:
            self.close_service(self.service)


def run_player(work, case, args=(), timeout=240):
    folder = work / "raw" / case
    folder.mkdir(parents=True, exist_ok=False)
    mac = work / "CarLab.app/Contents/MacOS"
    binary, = (file for file in mac.iterdir() if not file.name.startswith("."))
    cmd = [str(binary), "-screen-fullscreen", "0", "-background", "-force-metal", "-screen-width", "1280", "-screen-height", "720",
           "-logFile", str(folder / "player.log"), "-case", case, "-recordTo", str(folder), *args]
    start = time.monotonic()
    gpu = GPU()
    try:
        with (folder / "gpu.csv").open("w", newline="") as fp:
            output = csv.writer(fp)
            output.writerow(["unixMs", "devicePct"])
            child = subprocess.Popen(cmd, cwd=work, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            try:
                while child.poll() is None:
                    if time.monotonic() - start > timeout:
                        raise TimeoutError(f"Player timeout for {case}")
                    output.writerow([time.time_ns() // 1_000_000, gpu.sample()])
                    time.sleep(.05)
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()
    finally:
        gpu.close()
    log = (folder / "player.log").read_text(errors="replace")
    if child.returncode or "CAR COMPLETE "+case not in log or "Exception:" in log or (
            "variant " in log and "not found." in log) or "Shader error" in log:
        raise RuntimeError(f"{case} failed. Inspect {folder / 'player.log'}")
    print(f"{case:20s} {time.monotonic()-start:5.1f}s", flush=True)
    return folder
