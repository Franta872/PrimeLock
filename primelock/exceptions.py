class VaultError(Exception):
    def __init__(self, message: str = "Error in vault operation"):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return self.message

class InvalidPathError(VaultError):
    def __init__(self, message: str = "Path is invalid"):
        super().__init__(message)

class DatabaseError(VaultError):
    def __init__(self, message: str = "Error in database operation"):
        super().__init__(message)

class IntegrityCheckError(DatabaseError):
    def __init__(self, message: str = "Error in integrity of the database"):
        super().__init__(message)

class DatabaseKeyError(DatabaseError):
    def __init__(self, message: str = "Invalid key to the database"):
        super().__init__(message)

class FolderNotFoundInDBError(DatabaseError):
    def __init__(self, message: str = "Folder was not found in the database"):
        super().__init__(message)

class FileNotFoundInDBError(DatabaseError):
    def __init__(self, message: str = "File was not found in the database"):
        super().__init__(message)

class InvalidIDError(DatabaseError):
    def __init__(self, message: str = "File ID was not found in the database"):
        super().__init__(message)

class InvalidNameError(DatabaseError):
    def __init__(self, message: str = "Invalid database name"):
        super().__init__(message)

class DuplicateNameError(InvalidNameError):
    def __init__(self, message: str = "This name already exists in the database"):
        super().__init__(message)


class CryptographyError(VaultError):
    def __init__(self, message: str = "Error in cryptographic operation"):
        super().__init__(message)

class ManifestError(CryptographyError):
    def __init__(self, message: str = "Invalid manifest file"):
        super().__init__(message)
