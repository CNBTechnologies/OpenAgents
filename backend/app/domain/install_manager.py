import json
import os
import platform
import shutil
import venv
from dataclasses import asdict, dataclass
from pathlib import Path

from app.domain.execution_wrapper import ExecutionWrapper


@dataclass
class InstallReport:
    os_name: str
    os_release: str
    python_version: str
    dependencies_ok: bool
    redundant_install: bool
    success: bool
    target_version: str
    steps: list[dict]

    def to_json(self) -> dict:
        return asdict(self)


class OpenClawInstallManager:
    def __init__(self, root: str, execution_wrapper: ExecutionWrapper) -> None:
        self.root = Path(root)
        self.execution_wrapper = execution_wrapper
        self.venv_path = self.root / ".venv"
        self.bin_dir = "Scripts" if os.name == "nt" else "bin"

    def detect_dependencies(self) -> bool:
        required = ["python3", "git"]
        return all(shutil.which(dep) for dep in required)

    def install(self, target_version: str = "latest") -> InstallReport:
        self.root.mkdir(parents=True, exist_ok=True)
        redundant = (self.root / "VERSION").exists()
        steps = []

        dependencies_ok = self.detect_dependencies()
        steps.append({"step": "dependency_check", "ok": dependencies_ok})
        if not dependencies_ok:
            return InstallReport(platform.system(), platform.release(), platform.python_version(), False, redundant, False, target_version, steps)

        if not self.venv_path.exists():
            venv.create(self.venv_path, with_pip=True, clear=False)
            steps.append({"step": "venv_create", "ok": True})

        pip = self.venv_path / self.bin_dir / "pip"
        python_bin = self.venv_path / self.bin_dir / "python"
        steps.append({"step": "pip_upgrade", "result": self.execution_wrapper.run(f"{pip} install --upgrade pip")})
        steps.append({"step": "openclaw_install", "result": self.execution_wrapper.run(f"{pip} install openclaw=={target_version}" if target_version != "latest" else f"{pip} install openclaw")})

        (self.root / "VERSION").write_text(target_version, encoding="utf-8")
        manifest = {
            "version": target_version,
            "python": str(python_bin),
            "installed_at": self.execution_wrapper.resource_snapshot(),
        }
        (self.root / "install_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        return InstallReport(platform.system(), platform.release(), platform.python_version(), True, redundant, True, target_version, steps)

    def repair(self) -> dict:
        report = self.install(target_version=(self.root / "VERSION").read_text(encoding="utf-8") if (self.root / "VERSION").exists() else "latest")
        return {"action": "repair", "report": report.to_json()}

    def uninstall(self) -> dict:
        if self.root.exists():
            shutil.rmtree(self.root)
        return {"action": "uninstall", "success": True}
