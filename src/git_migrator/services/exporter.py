from collections import defaultdict

from git_migrator.config.schema import AppConfig
from git_migrator.models.inventory import GroupInventory, Inventory, InventorySource
from git_migrator.providers.base import SourceProvider


class Exporter:
    def __init__(self, source: SourceProvider, config: AppConfig) -> None:
        self.source = source
        self.config = config

    def export(self) -> Inventory:
        groups_by_path = {
            group.full_path: group.model_copy(update={"target": self.config.mapping.get(group.full_path, group.full_path), "projects": []})
            for group in self.source.list_groups()
        }
        projects_by_group: dict[str, list] = defaultdict(list)
        for project in self.source.list_projects(self.config.mapping):
            projects_by_group[project.namespace].append(project)
            if project.namespace not in groups_by_path:
                groups_by_path[project.namespace] = GroupInventory(
                    name=project.namespace.split("/")[-1],
                    full_path=project.namespace,
                    target=project.target_owner,
                    projects=[],
                )

        groups = []
        for full_path in sorted(groups_by_path):
            group = groups_by_path[full_path]
            groups.append(group.model_copy(update={"projects": sorted(projects_by_group[full_path], key=lambda item: item.full_path)}))

        return Inventory(
            source=InventorySource(provider="gitlab", url=str(self.config.gitlab.url)),
            groups=groups,
        )

