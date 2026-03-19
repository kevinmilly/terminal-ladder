import os
import platform
import shutil
from enum import Enum
from typing import Optional

class Platform(str, Enum):
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"

class Shell(str, Enum):
    BASH = "bash"
    ZSH = "zsh"
    POWERSHELL = "powershell"
    PWSH = "pwsh"

def detect_platform() -> Platform:
    p = platform.system().lower()
    if p == "windows":
        return Platform.WINDOWS
    elif p == "darwin":
        return Platform.MACOS
    else:
        return Platform.LINUX

def detect_shell() -> Optional[Shell]:
    # Check for shells in order of preference
    if detect_platform() == Platform.WINDOWS:
        if shutil.which("pwsh"):
            return Shell.PWSH
        return Shell.POWERSHELL
    else:
        if shutil.which("zsh"):
            return Shell.ZSH
        if shutil.which("bash"):
            return Shell.BASH
    return None

def get_platform_info():
    return {
        "platform": detect_platform(),
        "shell": detect_shell(),
        "os_version": platform.version(),
    }
