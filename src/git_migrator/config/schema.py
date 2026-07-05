from pathlib import Path

from pydantic import BaseModel, Field, HttpUrl


class GitLabConfig(BaseModel):
    url: HttpUrl
    token: str
    per_page: int = Field(default=100, ge=1, le=100)


class ForgejoConfig(BaseModel):
    url: HttpUrl
    token: str


class GitConfig(BaseModel):
    transport: str = Field(default="ssh", pattern="^(ssh|http)$")


class MigrationConfig(BaseModel):
    workers: int = Field(default=4, ge=1)
    retry_count: int = Field(default=3, ge=1)
    retry_delay_seconds: float = Field(default=5.0, ge=0)
    skip_archived: bool = True
    overwrite_existing: bool = False
    temp_dir: Path = Path(".migration-tmp")


class LoggingConfig(BaseModel):
    dir: Path = Path("logs")


class AppConfig(BaseModel):
    gitlab: GitLabConfig
    forgejo: ForgejoConfig
    mapping: dict[str, str] = Field(default_factory=dict)
    git: GitConfig = Field(default_factory=GitConfig)
    migration: MigrationConfig = Field(default_factory=MigrationConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

