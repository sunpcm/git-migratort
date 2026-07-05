from pathlib import Path

from git_migrator.config.schema import MigrationConfig
from git_migrator.models.inventory import RepositoryInventory
from git_migrator.models.migration import MigrationPlan, MigrationTask
from git_migrator.services.mirror import MirrorService


class FakeGitRunner:
    def __init__(self) -> None:
        self.calls = []

    def clone_mirror(self, source_url: str, destination: Path) -> None:
        self.calls.append(("clone", source_url, destination))
        destination.mkdir(parents=True)

    def push_mirror(self, mirror_path: Path, target_url: str) -> None:
        self.calls.append(("push", mirror_path, target_url))


def test_mirror_runs_clone_push_and_cleans_temp(tmp_path: Path) -> None:
    repo = RepositoryInventory(name="vtryon", path="vtryon", namespace="AI", full_path="AI/vtryon", target_owner="AI", target_name="vtryon", ssh_url="source")
    plan = MigrationPlan(
        repositories_to_migrate=[
            MigrationTask(repository=repo, source_url="source", target_url="target")
        ]
    )
    runner = FakeGitRunner()

    results = MirrorService(MigrationConfig(temp_dir=tmp_path, retry_delay_seconds=0), runner).run(plan, workers=1)

    assert results[0].status == "MIRRORED"
    assert [call[0] for call in runner.calls] == ["clone", "push"]
    assert list(tmp_path.iterdir()) == []

