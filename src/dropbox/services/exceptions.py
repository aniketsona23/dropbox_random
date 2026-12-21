class FolderNotFoundError(Exception):
    pass


class FileMetadataNotFound(Exception):
    pass


class FolderAlreadyExists(Exception):
    pass


class FileAlreadyExists(Exception):
    pass


class FolderCycleError(Exception):
    pass


class InvalidFolderMove(Exception):
    pass


class ParentFolderTrashed(Exception):
    pass


class InvalidRestoreOperation(Exception):
    pass