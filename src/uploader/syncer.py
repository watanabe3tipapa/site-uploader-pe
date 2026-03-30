from pathlib import Path
from typing import Callable

from .config import Config
from .ssh_client import SSHUploader
from .git_sync import GitSync


class Syncer:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = Config(config_path)
        self.ssh_uploader: SSHUploader | None = None
        self.git_sync: GitSync | None = None

    def sync(
        self,
        commit_message: str = "Auto sync upload",
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict:
        result = {
            "git": {"success": False, "error": None},
            "server": {"success": False, "uploaded": 0, "skipped": 0, "error": None},
            "success": False,
        }

        local_dir = Path(self.config.sync_local_dir).resolve()

        if not local_dir.exists():
            result["server"]["error"] = f"Local directory not found: {local_dir}"
            return result

        try:
            if progress_callback:
                progress_callback("Syncing to GitHub...")

            self.git_sync = GitSync(
                local_dir=str(local_dir),
                remote=self.config.git_remote,
                branch=self.config.git_branch,
                exclude_patterns=self.config.exclude_patterns,
            )
            git_result = self.git_sync.sync(commit_message, progress_callback)
            result["git"]["success"] = git_result["pushed"]
            result["git"]["error"] = git_result["error"]

        except Exception as e:
            result["git"]["error"] = str(e)
            if progress_callback:
                progress_callback(f"Git sync error: {e}")

        try:
            if progress_callback:
                progress_callback("Connecting to server...")

            self.ssh_uploader = SSHUploader(
                host=self.config.server_host,
                port=self.config.server_port,
                username=self.config.server_username,
                key_path=self.config.server_key_path,
                remote_dir=self.config.server_remote_dir,
            )
            self.ssh_uploader.connect()

            if progress_callback:
                progress_callback(f"Uploading to {self.config.server_host}...")

            uploaded, skipped = self.ssh_uploader.upload_directory(
                local_dir=local_dir,
                exclude_patterns=self.config.exclude_patterns,
                progress_callback=progress_callback,
            )

            result["server"]["success"] = True
            result["server"]["uploaded"] = uploaded
            result["server"]["skipped"] = skipped

            if progress_callback:
                progress_callback(
                    f"Upload complete: {uploaded} files uploaded, {skipped} skipped"
                )

        except Exception as e:
            result["server"]["error"] = str(e)
            if progress_callback:
                progress_callback(f"Server upload error: {e}")

        finally:
            if self.ssh_uploader:
                self.ssh_uploader.disconnect()

        result["success"] = result["git"]["success"] and result["server"]["success"]

        return result
