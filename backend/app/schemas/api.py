from datetime import datetime

from pydantic import BaseModel, Field


class AgentUpsertRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    version: str = "latest"
    config_yaml: str = "{}"


class InstallRequest(BaseModel):
    target_version: str = "latest"


class CommandRequest(BaseModel):
    command: str


class BackupRequest(BaseModel):
    label: str
    source_path: str


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=256)


class AgentResponse(BaseModel):
    id: int
    name: str
    version: str
    status: str
    updated_at: datetime
