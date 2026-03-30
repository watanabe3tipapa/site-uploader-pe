import os
from pathlib import Path
from typing import Callable

import paramiko
from paramiko import SSHClient, AutoAddPolicy


class SSHUploader:
    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        key_path: str,
        remote_dir: str,
    ):
        self.host = host
        self.port = port
        self.username = username
        self.key_path = Path(key_path).expanduser()
        self.remote_dir = remote_dir
        self.client: SSHClient | None = None
        self.sftp = None

    def connect(self) -> None:
        self.client = SSHClient()
        self.client.set_missing_host_key_policy(AutoAddPolicy())

        try:
            self.client.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                key_filename=str(self.key_path),
            )
            self.sftp = self.client.open_sftp()
        except FileNotFoundError:
            raise FileNotFoundError(f"SSH key not found: {self.key_path}")
        except Exception as e:
            raise ConnectionError(f"SSH connection failed: {e}")

    def disconnect(self) -> None:
        if self.sftp:
            self.sftp.close()
        if self.client:
            self.client.close()

    def upload_file(
        self,
        local_path: Path,
        remote_path: str,
        progress_callback: Callable[[str, int, int], None] | None = None,
    ) -> None:
        if not self.sftp:
            raise RuntimeError("Not connected. Call connect() first.")

        remote_full_path = f"{self.remote_dir}/{remote_path}"

        if progress_callback:
            file_size = local_path.stat().st_size
            progress_callback(str(local_path), 0, file_size)

        self.sftp.put(str(local_path), remote_full_path)

        if progress_callback:
            file_size = local_path.stat().st_size
            progress_callback(str(local_path), file_size, file_size)

    def upload_directory(
        self,
        local_dir: Path,
        exclude_patterns: list[str],
        progress_callback: Callable[[str, int, int], None] | None = None,
    ) -> tuple[int, int]:
        if not self.sftp:
            raise RuntimeError("Not connected. Call connect() first.")

        uploaded = 0
        skipped = 0

        for root, dirs, files in os.walk(local_dir):
            root_path = Path(root)
            rel_root = root_path.relative_to(local_dir)

            dirs[:] = [
                d
                for d in dirs
                if not self._is_excluded(str(rel_root / d), exclude_patterns)
            ]

            for file in files:
                file_path = root_path / file
                rel_path = rel_root / file

                if self._is_excluded(str(rel_path), exclude_patterns):
                    skipped += 1
                    continue

                remote_path = str(rel_path).replace("\\", "/")

                try:
                    self.upload_file(file_path, remote_path, progress_callback)
                    uploaded += 1
                except Exception as e:
                    print(f"Failed to upload {file_path}: {e}")
                    skipped += 1

        return uploaded, skipped

    def _is_excluded(self, path: str, patterns: list[str]) -> bool:
        path_parts = path.split(os.sep)
        for pattern in patterns:
            pattern_parts = pattern.split("/")
            if any(p in path_parts for p in pattern_parts):
                return True
            if pattern.startswith("*") and path.endswith(pattern[1:]):
                return True
            if pattern == path or pattern in path_parts:
                return True
        return False
