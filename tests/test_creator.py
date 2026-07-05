from git_migrator.models.inventory import RepositoryInventory
from git_migrator.models.migration import MigrationPlan
from git_migrator.services.creator import Creator


class FakeTarget:
    def __init__(self) -> None:
        self.orgs = set()
        self.repos = set()

    def organization_exists(self, name: str) -> bool:
        return name in self.orgs

    def create_organization(self, name: str) -> None:
        self.orgs.add(name)

    def repository_exists(self, owner: str, name: str) -> bool:
        return f"{owner}/{name}" in self.repos

    def create_repository(self, owner: str, name: str, private: bool = True) -> None:
        self.repos.add(f"{owner}/{name}")


def test_creator_is_idempotent() -> None:
    target = FakeTarget()
    repo = RepositoryInventory(name="vtryon", path="vtryon", namespace="AI", full_path="AI/vtryon", target_owner="AI", target_name="vtryon")
    plan = MigrationPlan(organizations_to_create=["AI"], repositories_to_create=["AI/vtryon"])

    first = Creator(target).apply(plan)
    second = Creator(target).apply(plan)

    assert first[0].status == "CREATED"
    assert second[0].status == "SKIPPED"
    assert repo.target_ref.full_name == "AI/vtryon"

