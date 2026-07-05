import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import perf_counter

from loguru import logger

from git_migrator.config.schema import MigrationConfig
from git_migrator.git.runner import GitRunner
from git_migrator.models.migration import MigrationPlan, MigrationResult, MigrationStatus, MigrationTask
from git_migrator.utils.retry import retry


class MirrorService:
    def __init__(self, config: MigrationConfig, git_runner: GitRunner | None = None) -> None:
        self.config = config
        self.git_runner = git_runner or GitRunner()

    def run(self, plan: MigrationPlan, workers: int | None = None) -> list[MigrationResult]:
        worker_count = workers or self.config.workers
        self.config.temp_dir.mkdir(parents=True, exist_ok=True)
        results: list[MigrationResult] = []
        with ThreadPoolExecutor(max_workers=worker_count) as executor:
            futures = [executor.submit(self._mirror_one, task) for task in plan.repositories_to_migrate]
            for future in as_completed(futures):
                results.append(future.result())
        return sorted(results, key=lambda item: item.repo)

    def _mirror_one(self, task: MigrationTask) -> MigrationResult:
        start = perf_counter()
        repo_label = task.repository.target_ref.full_name
        temp_parent = Path(tempfile.mkdtemp(prefix="mirror-", dir=self.config.temp_dir))
        mirror_path = temp_parent / f"{task.repository.target_name}.git"
        try:
            def operation() -> None:
                if mirror_path.exists():
                    shutil.rmtree(mirror_path)
                self.git_runner.clone_mirror(task.source_url, mirror_path)
                self.git_runner.push_mirror(mirror_path, task.target_url)

            retry(operation, self.config.retry_count, self.config.retry_delay_seconds)
            logger.info("Mirrored {}", repo_label)
            return MigrationResult(repo=repo_label, status=MigrationStatus.MIRRORED, elapsed_seconds=perf_counter() - start)
        except Exception as exc:
            logger.exception("Failed to mirror {}", repo_label)
            return MigrationResult(repo=repo_label, status=MigrationStatus.FAILED, elapsed_seconds=perf_counter() - start, message=str(exc))
        finally:
            shutil.rmtree(temp_parent, ignore_errors=True)

