from pathlib import Path

from git_migrator.config import load_config


def test_load_config_expands_env(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("GITLAB_TOKEN", "gitlab-token")
    monkeypatch.setenv("FORGEJO_TOKEN", "forgejo-token")
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        """
gitlab:
  url: https://gitlab.example.com
  token: ${GITLAB_TOKEN}
forgejo:
  url: https://forgejo.example.com
  token: ${FORGEJO_TOKEN}
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.gitlab.token == "gitlab-token"
    assert config.forgejo.token == "forgejo-token"
    assert config.migration.skip_archived is True

