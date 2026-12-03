from io import BytesIO
from uuid import uuid4

from dropbox.storage import storage

key = str(uuid4())

size = storage.save(key, BytesIO(b"Hello Ankybox"))

print(size)
print(storage.exists(key))
print(storage.get_path(key).read_bytes())

storage.delete(key)

print(storage.exists(key))