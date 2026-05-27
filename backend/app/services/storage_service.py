from pathlib import Path
from uuid import UUID

from app.core.config import Settings


class StorageService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_path = settings.storage_path
        if not self.base_path.is_absolute():
            self.base_path = Path.cwd() / self.base_path
        self.base_path.mkdir(parents=True, exist_ok=True)

    def upload_bytes(self, user_id: UUID, object_name: str, data: bytes, content_type: str) -> str:
        safe_name = object_name.replace("\\", "/").lstrip("/")
        path = self.base_path / str(user_id) / safe_name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path.relative_to(self.base_path)).replace("\\", "/")

    def upload_file(self, user_id: UUID, object_name: str, file_path: Path, content_type: str) -> str:
        return self.upload_bytes(user_id, object_name, file_path.read_bytes(), content_type)

    def read_bytes(self, path: str) -> bytes:
        return (self.base_path / path).read_bytes()

    def signed_url(self, path: str, expires_in: int = 3600) -> str | None:
        return f"{self.settings.api_public_url.rstrip('/')}/api/files/{path}"
