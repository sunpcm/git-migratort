from pathlib import Path

from git_migrator.models.inventory import GroupInventory, Inventory, InventorySource, RepositoryInventory
from git_migrator.models.repository import Branch, Tag
from git_migrator.services.verifier import Verifier


class FakeProvider:
    def __init__(self, head: str) -> None:
        self.head = head

    def list_branches(self, repo):
        return [Branch(name="main", commit_id=self.head)]

    def list_tags(self, repo):
        return [Tag(name="v1", commit_id=self.head)]

    def get_default_branch_head(self, repo):
        return self.head


def test_verifier_writes_markdown_report(tmp_path: Path) -> None:
    inventory = Inventory(
        source=InventorySource(provider="gitlab", url="https://gitlab.example.com"),
        groups=[
            GroupInventory(
                name="AI",
                full_path="AI",
                target="AI",
                projects=[
                    RepositoryInventory(name="vtryon", path="vtryon", namespace="AI", full_path="AI/vtryon", target_owner="AI", target_name="vtryon")
                ],
            )
        ],
    )
    output = tmp_path / "report.md"

    results = Verifier(FakeProvider("abc"), FakeProvider("abc")).verify(inventory, output)

    assert results[0].status == "VERIFIED"
    assert "| AI/vtryon |" in output.read_text(encoding="utf-8")

