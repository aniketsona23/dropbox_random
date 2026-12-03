class FolderNotFoundError(Exception):
    pass

class FileMetadataNotFound(Exception):
    pass

class FolderAlreadyExists(Exception):
    pass

class FolderCycleError(Exception):
    pass