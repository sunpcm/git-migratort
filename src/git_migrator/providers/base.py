from typing import Protocol

from git_migrator.models.inventory import GroupInventory, RepositoryInventory
from git_migrator.models.repository import Branch, RepositoryRef, Tag


class SourceProvider(Protocol):
    def list_groups(self) -> list[GroupInventory]:
        ...

    def list_projects(self, mapping: dict[str, str]) -> list[RepositoryInventory]:
        ...

    def list_branches(self, repo: RepositoryInventory | RepositoryRef) -> list[Branch]:
        ...

    def list_tags(self, repo: RepositoryInventory | RepositoryRef) -> list[Tag]:
        ...

    def get_default_branch_head(self, repo: RepositoryInventory | RepositoryRef) -> str | None:
        ...


class TargetProvider(Protocol):
    def organization_exists(self, name: str) -> bool:
        ...

    def create_organization(self, name: str) -> None:
        ...

    def repository_exists(self, owner: str, name: str) -> bool:
        ...

    def create_repository(self, owner: str, name: str, private: bool = True) -> None:
        ...

    def repository_clone_url(self, owner: str, name: str, transport: str) -> str:
        ...

    def list_branches(self, repo: RepositoryInventory | RepositoryRef) -> list[Branch]:
        ...

    def list_tags(self, repo: RepositoryInventory | RepositoryRef) -> list[Tag]:
        ...

    def get_default_branch_head(self, repo: RepositoryInventory | RepositoryRef) -> str | None:
        ...

