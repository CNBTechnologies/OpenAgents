import asyncio
import json
from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, WebSocket
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.domain.execution_wrapper import ExecutionWrapper
from app.domain.install_manager import OpenClawInstallManager
from app.infrastructure.db.models import AgentStatus, User
from app.infrastructure.db.session import get_db
from app.schemas.api import AgentUpsertRequest, BackupRequest, CommandRequest, InstallRequest, LoginRequest
from app.security.access_control import RateLimiter, require_role
from app.security.auth import create_access_token, current_principal, hash_password, verify_password
from app.security.command_guard import CommandSanitizer
from app.services.managers import AgentLifecycleManager, BackupRestoreManager, ConfigManager, InstallReportStore

router = APIRouter()
RATE_LIMITERS: dict[str, RateLimiter] = {}


def settings_dep() -> Settings:
    return get_settings()


def get_limiter(settings: Settings) -> RateLimiter:
    key = f"{settings.mode}:{settings.rate_limit_per_minute}"
    if key not in RATE_LIMITERS:
        RATE_LIMITERS[key] = RateLimiter(settings.rate_limit_per_minute)
    return RATE_LIMITERS[key]


@router.get("/health")
def health(settings: Settings = Depends(settings_dep)) -> dict:
    return {
        "status": "ok",
        "mode": settings.mode,
        "database": "postgres" if settings.mode == "enterprise" else "sqlite",
        "cache": "redis" if settings.use_redis else "none",
    }


@router.post("/auth/bootstrap")
def auth_bootstrap(db: Session = Depends(get_db), settings: Settings = Depends(settings_dep)) -> dict:
    existing = db.scalars(select(User).where(User.username == settings.bootstrap_admin_username)).first()
    if not existing:
        user = User(
            username=settings.bootstrap_admin_username,
            password_hash=hash_password(settings.bootstrap_admin_password.get_secret_value()),
            role="admin",
            is_active=True,
        )
        db.add(user)
        db.commit()
    return {"status": "ready", "mode": settings.mode, "bootstrap_user": settings.bootstrap_admin_username}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db), settings: Settings = Depends(settings_dep)) -> dict:
    user = db.scalars(select(User).where(User.username == payload.username)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=user.username, role=user.role, settings=settings)
    return {"access_token": token, "token_type": "bearer", "role": user.role}


@router.get("/diagnostics")
def diagnostics(settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal)) -> dict:
    wrapper = ExecutionWrapper(CommandSanitizer(settings))
    snapshot = wrapper.resource_snapshot()
    return {"timestamp": datetime.utcnow().isoformat(), "mode": settings.mode, "resource": snapshot, "actor": principal["sub"]}


@router.get("/agents")
def list_agents(
    db: Session = Depends(get_db),
    x_tenant_id: int | None = Header(default=None),
    principal: dict = Depends(current_principal),
) -> list[dict]:
    tenant_id = principal.get("tenant_id") if principal.get("tenant_id") else x_tenant_id
    manager = AgentLifecycleManager(db=db, tenant_id=tenant_id)
    return [{"id": a.id, "name": a.name, "version": a.version, "status": a.status.value} for a in manager.list_agents()]


@router.post("/agents")
def upsert_agent(payload: AgentUpsertRequest, db: Session = Depends(get_db), principal: dict = Depends(current_principal)) -> dict:
    require_role("operator", principal["role"])
    config = ConfigManager.validate_yaml(payload.config_yaml)
    manager = AgentLifecycleManager(db=db, tenant_id=principal.get("tenant_id"))
    agent = manager.upsert_agent(name=payload.name, version=payload.version, config=config)
    db.commit()
    return {"id": agent.id, "name": agent.name, "version": agent.version, "status": agent.status.value}


@router.post("/agents/{agent_id}/start")
def start_agent(agent_id: int, db: Session = Depends(get_db), principal: dict = Depends(current_principal)) -> dict:
    require_role("operator", principal["role"])
    manager = AgentLifecycleManager(db=db)
    agent = manager.set_status(agent_id, AgentStatus.running)
    db.commit()
    return {"id": agent.id, "status": agent.status.value}


@router.post("/agents/{agent_id}/stop")
def stop_agent(agent_id: int, db: Session = Depends(get_db), principal: dict = Depends(current_principal)) -> dict:
    require_role("operator", principal["role"])
    manager = AgentLifecycleManager(db=db)
    agent = manager.set_status(agent_id, AgentStatus.stopped)
    db.commit()
    return {"id": agent.id, "status": agent.status.value}


@router.post("/install")
def install(payload: InstallRequest, db: Session = Depends(get_db), settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal)) -> dict:
    wrapper = ExecutionWrapper(CommandSanitizer(settings))
    installer = OpenClawInstallManager(root=settings.openclaw_root, execution_wrapper=wrapper)
    report = installer.install(target_version=payload.target_version)
    InstallReportStore(db).persist(mode=settings.mode, target_version=payload.target_version, success=report.success, report=report.to_json(), tenant_id=principal.get("tenant_id"))
    db.commit()
    return report.to_json()


@router.post("/repair")
def repair(settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal)) -> dict:
    require_role("operator", principal["role"])
    wrapper = ExecutionWrapper(CommandSanitizer(settings))
    installer = OpenClawInstallManager(root=settings.openclaw_root, execution_wrapper=wrapper)
    return installer.repair()


@router.delete("/uninstall")
def uninstall(settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal)) -> dict:
    require_role("admin", principal["role"])
    wrapper = ExecutionWrapper(CommandSanitizer(settings))
    installer = OpenClawInstallManager(root=settings.openclaw_root, execution_wrapper=wrapper)
    return installer.uninstall()


@router.post("/execute")
def execute(payload: CommandRequest, settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal), x_client: str = Header(default="default")) -> dict:
    require_role("operator", principal["role"])
    if settings.mode == "enterprise":
        get_limiter(settings).enforce(x_client)
    wrapper = ExecutionWrapper(CommandSanitizer(settings))
    return wrapper.run(payload.command, cwd=settings.openclaw_root)


@router.post("/backup")
def backup(payload: BackupRequest, db: Session = Depends(get_db), settings: Settings = Depends(settings_dep), principal: dict = Depends(current_principal)) -> dict:
    require_role("operator", principal["role"])
    manager = BackupRestoreManager(db=db, backup_root=settings.backup_root)
    snapshot = manager.backup(label=payload.label, source_path=payload.source_path, tenant_id=principal.get("tenant_id"))
    db.commit()
    return {"id": snapshot.id, "path": snapshot.path, "label": snapshot.label}


@router.websocket("/ws/logs")
async def ws_logs(socket: WebSocket) -> None:
    await socket.accept()
    for idx in range(20):
        payload = {
            "ts": datetime.utcnow().isoformat(),
            "stream": "system",
            "line": f"OpenClaw log line {idx + 1}",
        }
        await socket.send_text(json.dumps(payload))
        await asyncio.sleep(0.4)
    await socket.close()
