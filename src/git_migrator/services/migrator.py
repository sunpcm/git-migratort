from pathlib import Path

from git_migrator.models.inventory import Inventory
from git_migrator.models.migration import MigrationResult
from git_migrator.services.creator import Creator
from git_migrator.services.exporter import Exporter
from git_migrator.services.mirror import MirrorService
from git_migrator.services.planner import Planner
from git_migrator.services.verifier import Verifier


class Migrator:
    def __init__(
        self,
        exporter: Exporter,
        planner: Planner,
        creator: Creator,
        mirror: MirrorService,
        verifier: Verifier,
    ) -> None:
        self.exporter = exporter
        self.planner = planner
        self.creator = creator
        self.mirror = mirror
        self.verifier = verifier

    def migrate(self, inventory_path: Path, report_path: Path, workers: int | None = None) -> list[MigrationResult]:
        inventory = self.exporter.export()
        inventory.save(inventory_path)
        plan = self.planner.build(inventory)
        results: list[MigrationResult] = []
        results.extend(self.creator.apply(plan))
        results.extend(self.mirror.run(plan, workers))
        results.extend(self.verifier.verify(inventory, report_path))
        return results

    def dry_run(self, inventory: Inventory):
        return self.planner.build(inventory)

