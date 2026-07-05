from git_migrator.config.schema import AppConfig, ForgejoConfig, GitLabConfig
from git_migrator.models.inventory import GroupInventory, Inventory, InventorySource, RepositoryInventory
from git_migrator.services.planner import Planner


class FakeTarget:
    def __init__(self, orgs=None, repos=None) -> None:
        self.orgs = set(orgs or [])
        self.repos = set(repos or [])

    def organization_exists(self, name: str) -> bool:
        return name in self.orgs

    def repository_exists(self, owner: str, name: str) -> bool:
        return f"{owner}/{name}" in self.repos

    def repository_clone_url(self, owner: str, name: str, transport: str) -> str:
        return f"git@forgejo.example.com:{owner}/{name}.git"


def _inventory() -> Inventory:
    return Inventory(
        source=InventorySource(provider="gitlab", url="https://gitlab.example.com"),
        groups=[
            GroupInventory(
                name="AI",
                full_path="AI",
                target="AI",
                projects=[
                    RepositoryInventory(name="active", path="active", namespace="AI", full_path="AI/active", target_owner="AI", target_name="active", ssh_url="git@gitlab.example.com:AI/active.git"),
                    RepositoryInventory(name="old", path="old", namespace="AI", full_path="AI/old", target_owner="AI", target_name="old", ssh_url="git@gitlab.example.com:AI/old.git", archived=True),
                ],
            )
        ],
    )


def test_planner_skips_archived_and_existing() -> None:
    config = AppConfig(
        gitlab=GitLabConfig(url="https://gitlab.example.com", token="x"),
        forgejo=ForgejoConfig(url="https://forgejo.example.com", token="x"),
    )

    plan = Planner(FakeTarget(orgs={"AI"}, repos={"AI/active"}), config).build(_inventory())

    assert plan.migrate_count == 0
    assert len(plan.skipped_archived) == 1
    assert len(plan.skipped_existing) == 1


def test_planner_creates_missing_repo() -> None:
    config = AppConfig(
        gitlab=GitLabConfig(url="https://gitlab.example.com", token="x"),
        forgejo=ForgejoConfig(url="https://forgejo.example.com", token="x"),
    )

    plan = Planner(FakeTarget(), config).build(_inventory())

    assert plan.organizations_to_create == ["AI"]
    assert plan.repositories_to_create == ["AI/active"]
    assert plan.migrate_count == 1

