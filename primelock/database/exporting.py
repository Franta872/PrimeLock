from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession
    from primelock.key_manager import VaultSession
from tempfile import NamedTemporaryFile
import zipfile
import os

def export_file(dest_path: str | Path, file_id: int, db_manager: "DBSession", key_manager: "VaultSession") -> None:
    dest_path = Path(dest_path)
    if dest_path.is_symlink():
        raise ValueError("Symbolic links are not supported")
    dest_path = Path(dest_path).resolve()
    # destination path
    if not dest_path.is_dir():
        raise NotADirectoryError

    file_path = dest_path / db_manager.get_name(file_id, "file")
    num = 1
    stem = file_path.stem
    suffix = file_path.suffix
    while file_path.exists() or file_path.is_symlink():
        file_path = dest_path / Path(f"{stem}({num}){suffix}")
        num += 1

    data = db_manager.get_file_data(file_id)
    plaintext = key_manager.decrypt(data) if data else b""
    with file_path.open("xb") as file:
        file.write(plaintext)

def export_folder(
        dest_path: str | Path, 
        dir_id: int, 
        db_manager: "DBSession", 
        key_manager: "VaultSession"
        ) -> None:
    dest_path = Path(dest_path)
    if dest_path.is_symlink():
        raise ValueError("Symbolic links are not supported")
    dest_path = Path(dest_path).resolve()
    if not dest_path.is_dir():
        raise NotADirectoryError

    name = db_manager.get_name(dir_id, "directory")
    archive_path = dest_path / f"{name}.zip"
    num = 1
    while archive_path.exists():
        archive_path = dest_path / f"{name}({num}).zip"
        num += 1

    with NamedTemporaryFile(
        dir=dest_path,
        mode="w+b",
        prefix=".primelock-",
        suffix="-tmp"
        ) as temp:
        temp_path = Path(dest_path) / temp.name

        with zipfile.ZipFile(temp_path, "w") as archive:
            export_loop(archive, PurePosixPath(""), dir_id, db_manager, key_manager)

        os.link(temp_path, archive_path)

def export_loop(
        archive: zipfile.ZipFile, 
        path_in_archive: PurePosixPath,
        dir_id: int, 
        db_manager: "DBSession", 
        key_manager: "VaultSession"
        ) -> None:
    folder_contents = db_manager.get_contents(dir_id)
    for item in folder_contents:
        if item["type"] == "file":
            data = db_manager.get_file_data(item["id"])
            decrypted_data = key_manager.decrypt(data) if data else b""
            archive.writestr(str(path_in_archive / item["name"]), decrypted_data)
        else:  # item["type"] == "folder"
            archive.mkdir(str(path_in_archive / item["name"]))
            export_loop(
                archive, 
                path_in_archive / item["name"], 
                item["id"],
                db_manager, 
                key_manager
                )
