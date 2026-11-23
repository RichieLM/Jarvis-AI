import platform

import psutil

import psutil


def is_process_running(process_name: str) -> bool:
    """
    Check whether a process with the given executable name
    is currently running.

    Example:
        is_process_running("notepad.exe")
    """
    target = process_name.strip().lower()

    if not target:
        raise ValueError("Process name cannot be empty.")

    for process in psutil.process_iter(["name"]):
        try:
            name = process.info["name"]

            if name and name.lower() == target:
                return True

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return False

def get_system_info() -> dict:
    """Get basic information about the computer."""
    memory = psutil.virtual_memory()

    return {
        "operating_system": platform.system(),
        "os_version": platform.version(),
        "processor": platform.processor(),
        "cpu_logical_cores": psutil.cpu_count(),
        "memory_total_gb": round(
            memory.total / (1024 ** 3),
            2,
        ),
        "memory_available_gb": round(
            memory.available / (1024 ** 3),
            2,
        ),
        "memory_usage_percent": memory.percent,
    }

def get_cpu_usage() -> dict:
    """Get the computer's current CPU usage."""
    return {
        "usage_percent": psutil.cpu_percent(
            interval=1,
        ),
        "physical_cores": psutil.cpu_count(
            logical=False,
        ),
        "logical_cores": psutil.cpu_count(
            logical=True,
        ),
    }

def get_memory_usage() -> dict:
    """Get the computer's current memory usage."""
    memory = psutil.virtual_memory()

    gigabyte = 1024 ** 3

    return {
        "total_gb": round(
            memory.total / gigabyte,
            2,
        ),
        "available_gb": round(
            memory.available / gigabyte,
            2,
        ),
        "used_gb": round(
            memory.used / gigabyte,
            2,
        ),
        "usage_percent": memory.percent,
    }

def get_disk_usage(path: str) -> dict:
    """Get disk usage for the drive containing a path."""
    usage = psutil.disk_usage(path)

    gigabyte = 1024 ** 3

    return {
        "total_gb": round(
            usage.total / gigabyte,
            2,
        ),
        "used_gb": round(
            usage.used / gigabyte,
            2,
        ),
        "free_gb": round(
            usage.free / gigabyte,
            2,
        ),
        "usage_percent": usage.percent,
    }

def list_processes() -> list[dict]:
    """List currently running processes."""
    processes = []

    for process in psutil.process_iter(
        ["pid", "name"]
    ):
        processes.append(
            {
                "pid": process.info["pid"],
                "name": process.info["name"],
            }
        )

    return processes