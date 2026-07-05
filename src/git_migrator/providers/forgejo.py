from git_migrator.config.schema import ForgejoConfig
from git_migrator.models.inventory import RepositoryInventory
from git_migrator.models.repository import Branch, RepositoryRef, Tag
from git_migrator.providers.http import RestClient


class ForgejoProvider:
    def __init__(self, config: ForgejoConfig) -> None:
        self.config = config
        self.client = RestClient(str(config.url), config.token, "Authorization")
        self.client.session.headers.update({"Authorization": f"token {config.token}"})

    def organization_exists(self, name: str) -> bool:
        response = self.client.session.get(self.client.url(f"/api/v1/orgs/{name}"))
        if response.status_code == 404:
            return False
        response.raise_for_status()
        return True

    def create_organization(self, name: str) -> None:
        self.client.post("/api/v1/orgs", json={"username": name, "full_name": name})

    def repository_exists(self, owner: str, name: str) -> bool:
        response = self.client.session.get(self.client.url(f"/api/v1/repos/{owner}/{name}"))
        if response.status_code == 404:
            return False
        response.raise_for_status()
        return True

    def create_repository(self, owner: str, name: str, private: bool = True) -> None:
        self.client.post(f"/api/v1/orgs/{owner}/repos", json={"name": name, "private": private})

    def repository_clone_url(self, owner: str, name: str, transport: str) -> str:
        if transport == "ssh":
            host = str(self.config.url).split("://", 1)[-1].rstrip("/")
            return f"git@{host}:{owner}/{name}.git"
        return f"{str(self.config.url).rstrip('/')}/{owner}/{name}.git"

    def list_branches(self, repo: RepositoryInventory | RepositoryRef) -> list[Branch]:
        ref = _target_ref(repo)
        payload = self.client.get(f"/api/v1/repos/{ref.owner}/{ref.name}/branches").json()
        return [
            Branch(name=str(item["name"]), commit_id=(item.get("commit") or {}).get("id"))
            for item in payload
        ]

    def list_tags(self, repo: RepositoryInventory | RepositoryRef) -> list[Tag]:
        ref = _target_ref(repo)
        payload = self.client.get(f"/api/v1/repos/{ref.owner}/{ref.name}/tags").json()
        return [
            Tag(name=str(item["name"]), commit_id=(item.get("commit") or {}).get("id"))
            for item in payload
        ]

    def get_default_branch_head(self, repo: RepositoryInventory | RepositoryRef) -> str | None:
        branches = self.list_branches(repo)
        default_name = repo.default_branch if isinstance(repo, RepositoryInventory) else None
        if default_name:
            for branch in branches:
                if branch.name == default_name:
                    return branch.commit_id
        return branches[0].commit_id if branches else None


def _target_ref(repo: RepositoryInventory | RepositoryRef) -> RepositoryRef:
    if isinstance(repo, RepositoryInventory):
        return repo.target_ref
    return repo

