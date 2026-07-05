from time import perf_counter

from loguru import logger

from git_migrator.models.migration import MigrationPlan, MigrationResult, MigrationStatus
from git_migrator.providers.base import TargetProvider


class Creator:
    def __init__(self, target: TargetProvider) -> None:
        self.target = target

    def apply(self, plan: MigrationPlan) -> list[MigrationResult]:
        results: list[MigrationResult] = []
        for organization in plan.organizations_to_create:
            start = perf_counter()
            if self.target.organization_exists(organization):
                results.append(MigrationResult(repo=organization, status=MigrationStatus.SKIPPED, elapsed_seconds=perf_counter() - start, message="organization exists"))
                continue
            self.target.create_organization(organization)
            logger.info("Created organization {}", organization)
            results.append(MigrationResult(repo=organization, status=MigrationStatus.CREATED, elapsed_seconds=perf_counter() - start, message="organization created"))

        for repo_name in plan.repositories_to_create:
            owner, name = repo_name.split("/", 1)
            start = perf_counter()
            if self.target.repository_exists(owner, name):
                results.append(MigrationResult(repo=repo_name, status=MigrationStatus.SKIPPED, elapsed_seconds=perf_counter() - start, message="repository exists"))
                continue
            self.target.create_repository(owner, name, private=True)
            logger.info("Created repository {}", repo_name)
            results.append(MigrationResult(repo=repo_name, status=MigrationStatus.CREATED, elapsed_seconds=perf_counter() - start, message="repository created"))
        return results

