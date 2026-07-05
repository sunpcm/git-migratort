from pathlib import Path

from git_migrator.models.inventory import GroupInventory, Inventory, InventorySource, RepositoryInventory


def test_inventory_round_trip(tmp_path: Path) -> None:
    inventory = Inventory(
        source=InventorySource(provider="gitlab", url="https://gitlab.example.com"),
        groups=[
            GroupInventory(
                name="AI",
                full_path="AI",
                target="AI",
                projects=[
                    RepositoryInventory(
                        name="vtryon",
                        path="vtryon",
                        namespace="AI",
                        full_path="AI/vtryon",
                        target_owner="AI",
                        target_name="vtryon",
                        ssh_url="git@gitlab.example.com:AI/vtryon.git",
                    )
                ],
            )
        ],
    )
    path = tmp_path / "inventory.json"

    inventory.save(path)
    loaded = Inventory.load(path)

    assert loaded.repositories[0].target_ref.full_name == "AI/vtryon"

