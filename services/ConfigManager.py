import json
from pathlib import Path


class ConfigManager:

    DEFAULT_CONFIG = {
        "host": "",
        "port": "3306",
        "database": "",
        "user": "",
        "password": "",
        "sql_repository": ""
    }

    def __init__(self, path: str = "config.json"):
        self.path = Path(path)
        self._ensure_exists()

    def _ensure_exists(self):
        if not self.path.exists():
            self.save(self.DEFAULT_CONFIG)

    def load(self) -> dict:
        self._ensure_exists()
        try:
            content = self.path.read_text(encoding="utf-8")
            config = json.loads(content)
        except Exception:
            config = {}

        merged = dict(self.DEFAULT_CONFIG)
        merged.update(config)
        return merged

    def save(self, config: dict):
        merged = dict(self.DEFAULT_CONFIG)
        merged.update(config)
        self.path.write_text(
            json.dumps(merged, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def update(self, **kwargs) -> dict:
        config = self.load()
        config.update(kwargs)
        self.save(config)
        return config

    def get(self) -> dict:
        return self.load()

    def get_safe_config(self) -> dict:
        config = self.load()
        safe = dict(config)
        if safe.get("password"):
            safe["password"] = "********"
        return safe

    def is_configured(self) -> bool:
        config = self.load()
        if not config.get("host"):
            return False
        return True

    def build_connection_params(self, database: str = None) -> dict:
        config = self.load()
        if not self.is_configured():
            raise Exception(
                "Connection is not configured. "
                "Use set_config or configure_connection to set the parameters."
            )

        params = {
            "host": config["host"],
            "port": int(config.get("port", 3306)),
            "user": config.get("user", ""),
            "password": config.get("password", ""),
            "database": database or config.get("database") or "mysql",
        }
        return params

    def get_host(self) -> str:
        return self.load().get("host", "")

    def get_sql_repository(self) -> str:
        return self.load().get("sql_repository", "")


config_manager = ConfigManager()
