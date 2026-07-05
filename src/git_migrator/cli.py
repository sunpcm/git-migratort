from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from git_migrator.config import load_config
from git_migrator.logging import setup_logging
from git_migrator.models.inventory import Inventory
from git_migrator.models.migration import MigrationPlan, MigrationResult
from git_migrator.providers import ForgejoProvider, GitLabProvider
from git_migrator.services import Creator, Exporter, MirrorService, Migrator, Planner, Verifier

app = typer.Typer(help="Enterprise Git repository migration toolkit.")
console = Console()


def _build_services(config_path: Path):
    config = load_config(config_path)
    setup_logging(config.logging.dir)
    source = GitLabProvider(config.gitlab)
    target = ForgejoProvider(config.forgejo)
    exporter = Exporter(source, config)
    planner = Planner(target, config)
    creator = Creator(target)
    mirror = MirrorService(config.migration)
    verifier = Verifier(source, target)
    return config, source, target, exporter, planner, creator, mirror, verifier


@app.command()
def export(
    config_path: Path = typer.Option(Path("config.yaml"), "--config", exists=True),
    output: Path = typer.Option(Path("inventory.json"), "--output"),
) -> None:
    _, _, _, exporter, *_ = _build_services(config_path)
    inventory = exporter.export()
    inventory.save(output)
    console.print(f"Inventory written to {output}")
    _print_inventory_summary(inventory)


@app.command()
def create(
    config_path: Path = typer.Option(Path("config.yaml"), "--config", exists=True),
    inventory_path: Path = typer.Option(Path("inventory.json"), "--inventory", exists=True),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    _, _, _, _, planner, creator, *_ = _build_services(config_path)
    inventory = Inventory.load(inventory_path)
    plan = planner.build(inventory)
    if dry_run:
        _print_plan(plan)
        return
    _print_results(creator.apply(plan))


@app.command()
def mirror(
    config_path: Path = typer.Option(Path("config.yaml"), "--config", exists=True),
    inventory_path: Path = typer.Option(Path("inventory.json"), "--inventory", exists=True),
    workers: int | None = typer.Option(None, "--workers"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    _, _, _, _, planner, _, mirror_service, _ = _build_services(config_path)
    inventory = Inventory.load(inventory_path)
    plan = planner.build(inventory)
    if dry_run:
        _print_plan(plan)
        return
    _print_results(mirror_service.run(plan, workers))


@app.command()
def verify(
    config_path: Path = typer.Option(Path("config.yaml"), "--config", exists=True),
    inventory_path: Path = typer.Option(Path("inventory.json"), "--inventory", exists=True),
    output: Path = typer.Option(Path("verification-report.md"), "--output"),
) -> None:
    _, _, _, _, _, _, _, verifier = _build_services(config_path)
    inventory = Inventory.load(inventory_path)
    _print_results(verifier.verify(inventory, output))
    console.print(f"Verification report written to {output}")


@app.command()
def migrate(
    config_path: Path = typer.Option(Path("config.yaml"), "--config", exists=True),
    inventory_path: Path = typer.Option(Path("inventory.json"), "--inventory"),
    report_path: Path = typer.Option(Path("verification-report.md"), "--report"),
    workers: int | None = typer.Option(None, "--workers"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    _, _, _, exporter, planner, creator, mirror_service, verifier = _build_services(config_path)
    inventory = exporter.export()
    inventory.save(inventory_path)
    plan = planner.build(inventory)
    if dry_run:
        _print_plan(plan)
        return
    migrator = Migrator(exporter, planner, creator, mirror_service, verifier)
    _print_results(migrator.migrate(inventory_path, report_path, workers))


def _print_inventory_summary(inventory: Inventory) -> None:
    table = Table(title="Inventory")
    table.add_column("Groups")
    table.add_column("Repositories")
    table.add_row(str(len(inventory.groups)), str(len(inventory.repositories)))
    console.print(table)


def _print_plan(plan: MigrationPlan) -> None:
    console.print("[bold]Will create:[/bold]")
    for organization in plan.organizations_to_create:
        console.print(f"  {organization}")
    console.print("")
    console.print(f"[bold]Will migrate:[/bold] {plan.migrate_count} repositories")
    console.print(f"[bold]Will skip:[/bold] {len(plan.skipped_archived)} archived repositories")
    console.print(f"[bold]Will overwrite:[/bold] {len(plan.overwrites)} repositories")
    if plan.skipped_existing:
        console.print(f"[bold]Existing repositories skipped:[/bold] {len(plan.skipped_existing)}")


def _print_results(results: list[MigrationResult]) -> None:
    table = Table()
    table.add_column("Repo")
    table.add_column("Status")
    table.add_column("Time")
    table.add_column("Message")
    for result in results:
        table.add_row(result.repo, result.status.value, f"{result.elapsed_seconds:.1f}s", result.message)
    console.print(table)


if __name__ == "__main__":
    app()

