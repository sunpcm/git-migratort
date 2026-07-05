from pathlib import Path
from time import perf_counter

from git_migrator.models.inventory import Inventory
from git_migrator.models.migration import MigrationResult, MigrationStatus
from git_migrator.providers.base import SourceProvider, TargetProvider


class Verifier:
    def __init__(self, source: SourceProvider, target: TargetProvider) -> None:
        self.source = source
        self.target = target

    def verify(self, inventory: Inventory, output: Path) -> list[MigrationResult]:
        rows: list[tuple[str, int, int, int, int, bool, str]] = []
        results: list[MigrationResult] = []
        for repo in inventory.repositories:
            start = perf_counter()
            source_branches = self.source.list_branches(repo)
            target_branches = self.target.list_branches(repo)
            source_tags = self.source.list_tags(repo)
            target_tags = self.target.list_tags(repo)
            source_head = self.source.get_default_branch_head(repo)
            target_head = self.target.get_default_branch_head(repo)
            ok = (
                len(source_branches) == len(target_branches)
                and len(source_tags) == len(target_tags)
                and source_head == target_head
            )
            notes = "" if ok else "branch/tag/head mismatch"
            rows.append((repo.target_ref.full_name, len(source_branches), len(target_branches), len(source_tags), len(target_tags), source_head == target_head, "OK" if ok else "FAILED"))
            results.append(MigrationResult(repo=repo.target_ref.full_name, status=MigrationStatus.VERIFIED if ok else MigrationStatus.FAILED, elapsed_seconds=perf_counter() - start, message=notes))
        output.write_text(_render_report(rows), encoding="utf-8")
        return results


def _render_report(rows: list[tuple[str, int, int, int, int, bool, str]]) -> str:
    lines = [
        "# Git Migration Verification Report",
        "",
        "| Repository | Source Branches | Target Branches | Source Tags | Target Tags | HEAD Match | Status |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for repo, source_branches, target_branches, source_tags, target_tags, head_match, status in rows:
        lines.append(
            f"| {repo} | {source_branches} | {target_branches} | {source_tags} | {target_tags} | {'yes' if head_match else 'no'} | {status} |"
        )
    lines.append("")
    return "\n".join(lines)

