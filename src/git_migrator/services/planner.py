from git_migrator.config.schema import AppConfig
from git_migrator.models.inventory import Inventory, RepositoryInventory
from git_migrator.models.migration import MigrationPlan, MigrationTask
from git_migrator.providers.base import TargetProvider


class Planner:
    def __init__(self, target: TargetProvider, config: AppConfig) -> None:
        self.target = target
        self.config = config

    def build(self, inventory: Inventory) -> MigrationPlan:
        organizations_to_create: list[str] = []
        repositories_to_create: list[str] = []
        repositories_to_migrate: list[MigrationTask] = []
        skipped_archived: list[RepositoryInventory] = []
        skipped_existing: list[RepositoryInventory] = []
        overwrites: list[RepositoryInventory] = []

        seen_orgs: set[str] = set()
        for repo in inventory.repositories:
            if repo.archived and self.config.migration.skip_archived:
                skipped_archived.append(repo)
                continue

            if repo.target_owner not in seen_orgs:
                seen_orgs.add(repo.target_owner)
                if not self.target.organization_exists(repo.target_owner):
                    organizations_to_create.append(repo.target_owner)

            exists = self.target.repository_exists(repo.target_owner, repo.target_name)
            if exists and not self.config.migration.overwrite_existing:
                skipped_existing.append(repo)
                continue
            if exists:
                overwrites.append(repo)
            else:
                repositories_to_create.append(repo.target_ref.full_name)

            repositories_to_migrate.append(
                MigrationTask(
                    repository=repo,
                    source_url=repo.source_url(self.config.git.transport),
                    target_url=self.target.repository_clone_url(repo.target_owner, repo.target_name, self.config.git.transport),
                    overwrite=exists,
                )
            )

        return MigrationPlan(
            organizations_to_create=sorted(set(organizations_to_create)),
            repositories_to_create=sorted(set(repositories_to_create)),
            repositories_to_migrate=repositories_to_migrate,
            skipped_archived=skipped_archived,
            skipped_existing=skipped_existing,
            overwrites=overwrites,
        )

