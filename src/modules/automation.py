"""
PC Automation Module for JARVIS.
Controls applications, windows, and system commands.
"""
import os
import subprocess
import psutil
import pyautogui
import time
from typing import List, Dict, Any, Optional
import win32gui
import win32con
import win32process

from ..utils.logger import logger
from ..utils.config_loader import get_config


class PCAutomation:
    """Handles PC automation tasks."""

    def __init__(self):
        """Initialize PC automation."""
        self.config = get_config()
        self.safe_mode = self.config.get("modules.automation.safe_mode", True)
        self.allowed_apps = self.config.get("modules.automation.allowed_apps", [])
        self.blocked_apps = self.config.get("modules.automation.blocked_apps", [])

        # Common app paths (Windows)
        self.app_paths = {
            "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            "firefox": "C:\\Program Files\\Mozilla Firefox\\firefox.exe",
            "edge": "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
            "code": "C:\\Users\\{}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe".format(
                os.getenv("USERNAME")
            ),
            "vscode": "C:\\Users\\{}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe".format(
                os.getenv("USERNAME")
            ),
            "notepad": "C:\\Windows\\System32\\notepad.exe",
            "calculator": "C:\\Windows\\System32\\calc.exe",
            "spotify": "C:\\Users\\{}\\AppData\\Roaming\\Spotify\\Spotify.exe".format(
                os.getenv("USERNAME")
            ),
        }

        logger.info("PC Automation module initialized")

    def open_app(self, app_name: str) -> Dict[str, Any]:
        """
        Open an application.

        Args:
            app_name: Name of app to open

        Returns:
            Dict with success status and message
        """
        try:
            app_name_lower = app_name.lower().strip()

            # Security check
            if self.safe_mode:
                if app_name_lower + ".exe" in self.blocked_apps:
                    return {
                        "success": False,
                        "message": f"App '{app_name}' is blocked for security reasons",
                    }

            # Check if app is already running
            if self._is_app_running(app_name_lower):
                logger.info(f"App '{app_name}' is already running")
                return {"success": True, "message": f"{app_name} is already running"}

            # Get app path
            if app_name_lower in self.app_paths:
                app_path = self.app_paths[app_name_lower]

                if os.path.exists(app_path):
                    subprocess.Popen(app_path)
                    logger.info(f"Opened app: {app_name}")
                    time.sleep(1)  # Wait for app to start
                    return {"success": True, "message": f"Opened {app_name}"}
                else:
                    return {
                        "success": False,
                        "message": f"App path not found: {app_path}",
                    }
            else:
                # Try to open using os.startfile
                try:
                    os.startfile(app_name)
                    return {"success": True, "message": f"Opened {app_name}"}
                except Exception:
                    return {
                        "success": False,
                        "message": f"Could not find app: {app_name}",
                    }

        except Exception as e:
            logger.error(f"Error opening app: {e}")
            return {"success": False, "message": str(e)}

    def close_app(self, app_name: str) -> Dict[str, Any]:
        """
        Close an application.

        Args:
            app_name: Name of app to close

        Returns:
            Dict with success status
        """
        try:
            app_name_lower = app_name.lower().strip()
            closed_count = 0

            # Find and terminate processes
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    proc_name = proc.info['name'].lower()

                    # Match process name
                    if app_name_lower in proc_name or proc_name.startswith(app_name_lower):
                        logger.info(f"Terminating process: {proc_name} (PID: {proc.info['pid']})")
                        proc.terminate()
                        closed_count += 1

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if closed_count > 0:
                return {
                    "success": True,
                    "message": f"Closed {closed_count} instance(s) of {app_name}",
                }
            else:
                return {
                    "success": False,
                    "message": f"App '{app_name}' is not running",
                }

        except Exception as e:
            logger.error(f"Error closing app: {e}")
            return {"success": False, "message": str(e)}

    def _is_app_running(self, app_name: str) -> bool:
        """Check if an app is currently running."""
        app_name_lower = app_name.lower()

        for proc in psutil.process_iter(['name']):
            try:
                if app_name_lower in proc.info['name'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return False

    def list_running_apps(self) -> List[Dict[str, Any]]:
        """
        Get list of running applications.

        Returns:
            List of running apps with details
        """
        apps = []

        for proc in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_percent']):
            try:
                apps.append(
                    {
                        "name": proc.info['name'],
                        "pid": proc.info['pid'],
                        "cpu_percent": proc.info['cpu_percent'],
                        "memory_percent": proc.info['memory_percent'],
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return apps

    def get_active_window(self) -> Dict[str, Any]:
        """
        Get information about the currently active window.

        Returns:
            Dict with window title and process name
        """
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)

            # Get process name
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)

            return {
                "success": True,
                "title": title,
                "process": process.name(),
                "pid": pid,
            }

        except Exception as e:
            logger.error(f"Error getting active window: {e}")
            return {"success": False, "message": str(e)}

    def minimize_window(self) -> Dict[str, Any]:
        """Minimize the active window."""
        try:
            hwnd = win32gui.GetForegroundWindow()
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            return {"success": True, "message": "Window minimized"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def maximize_window(self) -> Dict[str, Any]:
        """Maximize the active window."""
        try:
            hwnd = win32gui.GetForegroundWindow()
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            return {"success": True, "message": "Window maximized"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def type_text(self, text: str, interval: float = 0.05) -> Dict[str, Any]:
        """
        Type text using keyboard automation.

        Args:
            text: Text to type
            interval: Delay between keystrokes

        Returns:
            Dict with success status
        """
        try:
            pyautogui.write(text, interval=interval)
            return {"success": True, "message": f"Typed: {text}"}
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return {"success": False, "message": str(e)}

    def press_key(self, key: str) -> Dict[str, Any]:
        """
        Press a keyboard key.

        Args:
            key: Key name (e.g., 'enter', 'esc', 'ctrl')

        Returns:
            Dict with success status
        """
        try:
            pyautogui.press(key)
            return {"success": True, "message": f"Pressed key: {key}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def hotkey(self, *keys: str) -> Dict[str, Any]:
        """
        Press a keyboard shortcut.

        Args:
            *keys: Keys to press together (e.g., 'ctrl', 'c')

        Returns:
            Dict with success status
        """
        try:
            pyautogui.hotkey(*keys)
            return {"success": True, "message": f"Pressed: {'+'.join(keys)}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get system performance information.

        Returns:
            Dict with CPU, memory, disk usage
        """
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            info = {
                "success": True,
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": memory.available / (1024**3),
                "disk_percent": disk.percent,
                "disk_free_gb": disk.free / (1024**3),
            }

            # GPU info (if available)
            try:
                import GPUtil
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu = gpus[0]
                    info["gpu_name"] = gpu.name
                    info["gpu_percent"] = gpu.load * 100
                    info["gpu_memory_percent"] = gpu.memoryUtil * 100
            except Exception:
                pass

            return info

        except Exception as e:
            logger.error(f"Error getting system info: {e}")
            return {"success": False, "message": str(e)}

    def execute_command(self, command: str) -> Dict[str, Any]:
        """
        Execute a system command.

        Args:
            command: Shell command to execute

        Returns:
            Dict with command output
        """
        if self.safe_mode:
            # Block dangerous commands
            dangerous_keywords = ["rm", "del", "format", "rd", "rmdir"]
            if any(keyword in command.lower() for keyword in dangerous_keywords):
                return {
                    "success": False,
                    "message": "Command blocked for safety reasons",
                }

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )

            return {
                "success": True,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
            }

        except subprocess.TimeoutExpired:
            return {"success": False, "message": "Command timed out"}
        except Exception as e:
            logger.error(f"Command execution error: {e}")
            return {"success": False, "message": str(e)}
