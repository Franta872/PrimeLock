from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession
    from primelock.key_manager import VaultSession
from pathlib import Path
import os
from primelock.constants import IMPORT_SIZE_LIMIT
from primelock.database.validation import validate_item_name
from primelock.exceptions import DuplicateNameError

def import_file(file_path: str | Path, parent_folder_id: int, db_manager: "DBSession", key_manager: "VaultSession") -> None:
    file_path = Path(file_path)

    if file_path.is_symlink():
        raise ValueError("Symbolic links are not supported")
    
    file_path = file_path.resolve()

    name = file_path.name

    if not file_path.exists():
        raise FileNotFoundError("File does not exist")
    if not file_path.is_file():
        raise FileNotFoundError("Path is not a file")
    if not os.access(file_path, os.R_OK):
        raise PermissionError("Insufficient permissions for reading")
    
    with file_path.open("rb") as file:
        data = file.read(IMPORT_SIZE_LIMIT + 1)

    size = len(data)
    if size > IMPORT_SIZE_LIMIT:
        raise ValueError("File exceeds the maximum allowed size")


    validate_item_name(name)
    if db_manager.is_name_occupied(name, parent_folder_id):
        raise DuplicateNameError

    encrypted_file = key_manager.encrypt(data)

    db_manager.create_file(name, parent_folder_id, encrypted_file, size)
