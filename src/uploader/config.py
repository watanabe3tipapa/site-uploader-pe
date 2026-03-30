import os
from pathlib import Path
from typing import Any

import yaml


class Config:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path).expanduser()
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, "r", encoding="utf-8") as f:
            self._data: dict[str, Any] = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self._data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        if isinstance(value, str):
            return os.path.expanduser(value)
        return value

    @property
    def server_host(self) -> str:
        return self.get("server.host", "")

    @property
    def server_port(self) -> int:
        return int(self.get("server.port", 22))

    @property
    def server_username(self) -> str:
        return self.get("server.username", "")

    @property
    def server_key_path(self) -> str:
        return self.get("server.key_path", "~/.ssh/id_rsa")

    @property
    def server_remote_dir(self) -> str:
        return self.get("server.remote_dir", "/var/www/html")

    @property
    def git_remote(self) -> str:
        return self.get("git.remote", "origin")

    @property
    def git_branch(self) -> str:
        return self.get("git.branch", "main")

    @property
    def sync_local_dir(self) -> str:
        return self.get("sync.local_dir", "./public")

    @property
    def exclude_patterns(self) -> list[str]:
        return self.get("sync.exclude_patterns", [])
