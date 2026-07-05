from git_migrator.config.schema import AppConfig, ForgejoConfig, GitLabConfig
from git_migrator.models.inventory import GroupInventory, RepositoryInventory
from git_migrator.services.exporter import Exporter


class FakeSource:
    def list_groups(self):
        return [GroupInventory(name="AI", full_path="AI", target="AI", projects=[])]

    def list_projects(self, mapping):
        return [
            RepositoryInventory(
                name="vtryon",
                path="vtryon",
                namespace="AI",
                full_path="AI/vtryon",
                target_owner=mapping["AI"],
                target_name="vtryon",
                ssh_url="git@gitlab.example.com:AI/vtryon.git",
            )
        ]


def test_exporter_groups_projects_by_namespace() -> None:
    config = AppConfig(
        gitlab=GitLabConfig(url="https://gitlab.example.com", token="x"),
        forgejo=ForgejoConfig(url="https://forgejo.example.com", token="x"),
        mapping={"AI": "TargetAI"},
    )

    inventory = Exporter(FakeSource(), config).export()

    assert inventory.groups[0].target == "TargetAI"
    assert inventory.repositories[0].target_owner == "TargetAI"

