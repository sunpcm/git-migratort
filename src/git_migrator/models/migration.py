from enum import StrEnum

from pydantic import BaseModel, Field

from git_migrator.models.inventory import RepositoryInventory


class MigrationStatus(StrEnum):
    PLANNED = "PLANNED"
    CREATED = "CREATED"
    SKIPPED = "SKIPPED"
    MIRRORED = "MIRRORED"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"


class MigrationTask(BaseModel):
    repository: RepositoryInventory
    source_url: str
    target_url: str
    overwrite: bool = False


class MigrationPlan(BaseModel):
    organizations_to_create: list[str] = Field(default_factory=list)
    repositories_to_create: list[str] = Field(default_factory=list)
    repositories_to_migrate: list[MigrationTask] = Field(default_factory=list)
    skipped_archived: list[RepositoryInventory] = Field(default_factory=list)
    skipped_existing: list[RepositoryInventory] = Field(default_factory=list)
    overwrites: list[RepositoryInventory] = Field(default_factory=list)

    @property
    def migrate_count(self) -> int:
        return len(self.repositories_to_migrate)


class MigrationResult(BaseModel):
    repo: str
    status: MigrationStatus
    elapsed_seconds: float
    message: str = ""

