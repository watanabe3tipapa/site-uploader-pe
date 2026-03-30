import os
from pathlib import Path
from typing import Callable

from git import Git, Repo, InvalidGitRepositoryError


class GitSync:
    def __init__(
        self,
        local_dir: str,
        remote: str,
        branch: str,
        exclude_patterns: list[str],
    ):
        self.local_dir = Path(local_dir).resolve()
        self.remote = remote
        self.branch = branch
        self.exclude_patterns = exclude_patterns

        try:
            self.repo = Repo(self.local_dir)
        except InvalidGitRepositoryError:
            raise RuntimeError(f"Not a git repository: {self.local_dir}")

        self.git = Git(str(self.local_dir))

    def add_and_commit(self, message: str = "Auto sync upload") -> tuple[int, int]:
        added_files = 0
        committed_files = 0

        if self.repo.is_dirty():
            self.repo.index.add("*")
            added_files = len(self.repo.index.diff("HEAD"))
            self.repo.index.commit(message)
            committed_files = 1

        return added_files, committed_files

    def push(
        self,
        progress_callback: Callable[[str], None] | None = None,
    ) -> bool:
        if progress_callback:
            progress_callback(f"Pushing to {self.remote}/{self.branch}...")

        try:
            self.git.push(self.remote, self.branch)
            return True
        except Exception as e:
            if progress_callback:
                progress_callback(f"Push failed: {e}")
            return False

    def sync(
        self,
        commit_message: str = "Auto sync upload",
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict:
        result = {
            "added": 0,
            "committed": 0,
            "pushed": False,
            "error": None,
        }

        try:
            if progress_callback:
                progress_callback("Staging and committing changes...")

            added, committed = self.add_and_commit(commit_message)
            result["added"] = added
            result["committed"] = committed

            if committed > 0:
                if progress_callback:
                    progress_callback(f"Pushing to {self.remote}/{self.branch}...")
                result["pushed"] = self.push(progress_callback)
            else:
                result["pushed"] = True
                if progress_callback:
                    progress_callback("No changes to commit")

        except Exception as e:
            result["error"] = str(e)
            if progress_callback:
                progress_callback(f"Error: {e}")

        return result
