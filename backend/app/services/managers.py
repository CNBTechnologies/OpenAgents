import json
import tarfile
from datetime import datetime
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import Agent, AgentStatus, AuditLog, BackupSnapshot, InstallationReport


class ConfigManager:
    @staticmethod
    def validate_yaml(content: str) -> dict:
        parsed = yaml.safe_load(content) or {}
        if not isinstance(parsed, dict):
            raise ValueError("YAML must define an object at root")
        return parsed


class AgentLifecycleManager:
    def __init__(self, db: Session, tenant_id: int | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id

    def list_agents(self) -> list[Agent]:
        query = select(Agent)
        if self.tenant_id:
            query = query.where(Agent.tenant_id == self.tenant_id)
        return list(self.db.scalars(query))

    def upsert_agent(self, name: str, version: str, config: dict) -> Agent:
        query = select(Agent).where(Agent.name == name)
        if self.tenant_id:
            query = query.where(Agent.tenant_id == self.tenant_id)
        existing = self.db.scalars(query).first()
        if existing:
            existing.version = version
            existing.config = config
            agent = existing
        else:
            agent = Agent(name=name, version=version, config=config, tenant_id=self.tenant_id)
            self.db.add(agent)
        self.db.flush()
        return agent

    def set_status(self, agent_id: int, status: AgentStatus) -> Agent:
        agent = self.db.get(Agent, agent_id)
        if not agent:
            raise ValueError("Agent not found")
        agent.status = status
        self.db.flush()
        return agent


class BackupRestoreManager:
    def __init__(self, db: Session, backup_root: str) -> None:
        self.db = db
        self.backup_root = Path(backup_root)
        self.backup_root.mkdir(parents=True, exist_ok=True)

    def backup(self, label: str, source_path: str, tenant_id: int | None = None) -> BackupSnapshot:
        archive = self.backup_root / f"{label}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(source_path, arcname=Path(source_path).name)

        snapshot = BackupSnapshot(label=label, path=str(archive), metadata_json={"source": source_path}, tenant_id=tenant_id)
        self.db.add(snapshot)
        self.db.flush()
        return snapshot

    @staticmethod
    def restore(archive_path: str, destination: str) -> dict:
        target = Path(destination)
        target.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive_path, "r:gz") as tar:
            tar.extractall(path=target)
        return {"restored": True, "destination": str(target)}


class AuditManager:
    def __init__(self, db: Session) -> None:
        self.db = db

    def record(self, actor: str, action: str, resource: str, details: dict, tenant_id: int | None = None) -> AuditLog:
        log = AuditLog(actor=actor, action=action, resource=resource, details=details, tenant_id=tenant_id)
        self.db.add(log)
        self.db.flush()
        return log


class InstallReportStore:
    def __init__(self, db: Session) -> None:
        self.db = db

    def persist(self, mode: str, target_version: str, success: bool, report: dict, tenant_id: int | None = None) -> InstallationReport:
        item = InstallationReport(mode=mode, target_version=target_version, success=success, report_json=report, tenant_id=tenant_id)
        self.db.add(item)
        self.db.flush()
        return item

    @staticmethod
    def serialize(report: dict) -> str:
        return json.dumps(report, indent=2)
