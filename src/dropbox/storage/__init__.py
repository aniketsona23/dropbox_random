from dropbox.config import settings
from dropbox.storage.local import LocalStorage

storage = LocalStorage(
    root=settings.STORAGE_ROOT,
    max_file_size=settings.MAX_FILE_SIZE,
    chunk_size=settings.FILE_CHUNK_SIZE,
)
