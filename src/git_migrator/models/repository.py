from pydantic import BaseModel


class RepositoryRef(BaseModel):
    owner: str
    name: str

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.name}"


class Branch(BaseModel):
    name: str
    commit_id: str | None = None


class Tag(BaseModel):
    name: str
    commit_id: str | None = None

