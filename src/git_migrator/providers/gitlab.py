from urllib.parse import quote

from git_migrator.config.schema import GitLabConfig
from git_migrator.models.inventory import GroupInventory, RepositoryInventory
from git_migrator.models.repository import Branch, RepositoryRef, Tag
from git_migrator.providers.http import RestClient


class GitLabProvider:
    def __init__(self, config: GitLabConfig) -> None:
        self.config = config
        self.client = RestClient(str(config.url), config.token, "PRIVATE-TOKEN")

    def _api(self, path: str) -> str:
        return f"/api/v4/{path.lstrip('/')}"

    def list_groups(self) -> list[GroupInventory]:
        groups: list[GroupInventory] = []
        params = {"per_page": self.config.per_page, "all_available": "true"}
        for item in self.client.paginated_get(self._api("groups"), params=params):
            full_path = str(item.get("full_path") or item.get("path") or item["name"])
            groups.append(
                GroupInventory(
                    name=str(item.get("name") or item.get("path") or full_path),
                    full_path=full_path,
                    target=full_path,
                    projects=[],
                )
            )
        return groups

    def list_projects(self, mapping: dict[str, str]) -> list[RepositoryInventory]:
        projects: list[RepositoryInventory] = []
        params = {
            "per_page": self.config.per_page,
            "membership": "true",
            "simple": "false",
            "order_by": "path",
            "sort": "asc",
        }
        for item in self.client.paginated_get(self._api("projects"), params=params):
            namespace_data = item.get("namespace") or {}
            namespace = str(namespace_data.get("full_path") or namespace_data.get("path") or "")
            target_owner = mapping.get(namespace, mapping.get(namespace.split("/")[0], namespace))
            visibility = str(item.get("visibility") or "private")
            projects.append(
                RepositoryInventory(
                    name=str(item.get("name") or item["path"]),
                    path=str(item["path"]),
                    namespace=namespace,
                    full_path=str(item.get("path_with_namespace") or f"{namespace}/{item['path']}"),
                    target_owner=target_owner,
                    target_name=str(item["path"]),
                    ssh_url=item.get("ssh_url_to_repo"),
                    http_url=item.get("http_url_to_repo"),
                    default_branch=item.get("default_branch"),
                    archived=bool(item.get("archived", False)),
                    visibility=visibility if visibility in {"private", "internal", "public"} else "private",
                )
            )
        return projects

    def list_branches(self, repo: RepositoryInventory | RepositoryRef) -> list[Branch]:
        encoded = self._encoded_project(repo)
        branches: list[Branch] = []
        for item in self.client.paginated_get(self._api(f"projects/{encoded}/repository/branches"), {"per_page": self.config.per_page}):
            commit = item.get("commit") or {}
            branches.append(Branch(name=str(item["name"]), commit_id=commit.get("id")))
        return branches

    def list_tags(self, repo: RepositoryInventory | RepositoryRef) -> list[Tag]:
        encoded = self._encoded_project(repo)
        tags: list[Tag] = []
        for item in self.client.paginated_get(self._api(f"projects/{encoded}/repository/tags"), {"per_page": self.config.per_page}):
            commit = item.get("commit") or {}
            tags.append(Tag(name=str(item["name"]), commit_id=commit.get("id")))
        return tags

    def get_default_branch_head(self, repo: RepositoryInventory | RepositoryRef) -> str | None:
        branches = self.list_branches(repo)
        default_name = repo.default_branch if isinstance(repo, RepositoryInventory) else None
        if default_name:
            for branch in branches:
                if branch.name == default_name:
                    return branch.commit_id
        return branches[0].commit_id if branches else None

    def _encoded_project(self, repo: RepositoryInventory | RepositoryRef) -> str:
        if isinstance(repo, RepositoryInventory):
            value = repo.full_path
        else:
            value = repo.full_name
        return quote(value, safe="")

