import subprocess
from datetime import datetime

import psutil

from app.security.command_guard import CommandSanitizer


class ExecutionWrapper:
    def __init__(self, sanitizer: CommandSanitizer) -> None:
        self.sanitizer = sanitizer

    def run(self, command: str, cwd: str | None = None, timeout: int = 300) -> dict:
        parts = self.sanitizer.validate(command)
        process = subprocess.run(parts, cwd=cwd, timeout=timeout, capture_output=True, text=True)
        return {
            "command": command,
            "returncode": process.returncode,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "timestamp": datetime.utcnow().isoformat(),
        }

    @staticmethod
    def resource_snapshot() -> dict:
        vm = psutil.virtual_memory()
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.2),
            "memory_percent": vm.percent,
            "memory_available_mb": round(vm.available / 1024 / 1024, 2),
            "load_avg": getattr(psutil, "getloadavg", lambda: (0.0, 0.0, 0.0))(),
        }
