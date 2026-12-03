from pathlib import Path
from typing import BinaryIO
from uuid import UUID

from dropbox.storage.exceptions import FileTooLargeError


class LocalStorage:
    def __init__(self, root: Path, max_file_size: int, chunk_size: int) -> None:
        self.root = root.resolve()
        self.max_file_size = max_file_size
        self.chunk_size = chunk_size

        self.root.mkdir(parents=True, exist_ok=True)

    def get_path(self, storage_key: str) -> Path:
        return self.root / str(UUID(storage_key))

    def save(self, storage_key: str, source: BinaryIO) -> int:
        dest_path = self.get_path(storage_key)
        total_bytes = 0
        created = False
        try:
            with open(dest_path, "xb") as destination:
                created = True

                while data_chunk := source.read(self.chunk_size):
                    total_bytes += len(data_chunk)

                    if total_bytes > self.max_file_size:
                        raise FileTooLargeError("File size limit exceeded")

                    destination.write(data_chunk)
        except Exception:
            if created:
                dest_path.unlink(missing_ok=True)

            raise

        return total_bytes

    def exists(self, storage_key: str) -> bool:
        return self.get_path(storage_key).is_file()

    def delete(self, storage_key: str) -> None:
        self.get_path(storage_key).unlink(missing_ok=True)
