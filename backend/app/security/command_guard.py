import re
import shlex
from pathlib import Path

from app.core.config import Settings

SAFE_PATTERN = re.compile(r"^[a-zA-Z0-9_./:\-= ]+$")


class CommandSanitizer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def validate(self, command: str) -> list[str]:
        if not SAFE_PATTERN.match(command):
            raise ValueError("Command includes unsupported characters")

        parts = shlex.split(command)
        if not parts:
            raise ValueError("Command cannot be empty")

        prefix = Path(parts[0]).name
        if prefix not in self.settings.allowed_command_prefixes:
            raise PermissionError(f"Command prefix '{prefix}' is not allowed")

        forbidden_tokens = {"rm", "shutdown", "reboot", "mkfs", "dd", "curl|bash", "wget|bash"}
        if any(token in command for token in forbidden_tokens):
            raise PermissionError("Potentially destructive command blocked")

        return parts
