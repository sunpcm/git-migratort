from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from git_migrator.models.repository import RepositoryRef


class InventorySource(BaseModel):
    provider: str
    url: str


class RepositoryInventory(BaseModel):
    name: str
    path: str
    namespace: str
    full_path: str
    target_owner: str
    target_name: str
    ssh_url: str | None = None
    http_url: str | None = None
    default_branch: str | None = None
    archived: bool = False
    visibility: Literal["private", "internal", "public"] = "private"

    @property
    def source_ref(self) -> RepositoryRef:
        return RepositoryRef(owner=self.namespace, name=self.path)

    @property
    def target_ref(self) -> RepositoryRef:
        return RepositoryRef(owner=self.target_owner, name=self.target_name)

    def source_url(self, transport: str) -> str:
        if transport == "ssh" and self.ssh_url:
            return self.ssh_url
        if self.http_url:
            return self.http_url
        if self.ssh_url:
            return self.ssh_url
        raise ValueError(f"Repository {self.full_path} does not have a usable source URL")


class GroupInventory(BaseModel):
    name: str
    full_path: str
    target: str
    projects: list[RepositoryInventory] = Field(default_factory=list)


class Inventory(BaseModel):
    source: InventorySource
    groups: list[GroupInventory] = Field(default_factory=list)

    @property
    def repositories(self) -> list[RepositoryInventory]:
        return [project for group in self.groups for project in group.projects]

    def save(self, path: Path) -> None:
        path.write_text(self.model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Inventory":
        return cls.model_validate_json(path.read_text(encoding="utf-8"))

