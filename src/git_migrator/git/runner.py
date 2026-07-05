import subprocess
from pathlib import Path

from git_migrator.utils.sanitize import sanitize


class GitRunner:
    def clone_mirror(self, source_url: str, destination: Path) -> None:
        self._run(["git", "clone", "--mirror", source_url, str(destination)])

    def push_mirror(self, mirror_path: Path, target_url: str) -> None:
        self._run(["git", "push", "--mirror", target_url], cwd=mirror_path)

    def _run(self, args: list[str], cwd: Path | None = None) -> None:
        result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=False)
        if result.returncode != 0:
            stderr = sanitize(result.stderr.strip())
            stdout = sanitize(result.stdout.strip())
            message = stderr or stdout or f"command exited with {result.returncode}"
            raise RuntimeError(message)

