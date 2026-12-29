from primelock.constants import VaultManifestType
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession
from pathlib import Path
from primelock.database import validation
from tempfile import TemporaryDirectory
import os
import json
import zipfile

def save_vault(manifest: VaultManifestType, db_manager: "DBSession") -> None:
    open_db_path = Path(db_manager.path).resolve()
    validation.validate_manifest(manifest)

    if not open_db_path.exists():
        raise FileNotFoundError
    if not open_db_path.is_file():
        raise FileNotFoundError("Path does not contain a file.")
    if db_manager.original_vault_path is None:
        raise ValueError("Original vault path is not available")
    if db_manager.db.in_transaction:
        raise RuntimeError("Database has an unfinished transaction")
    if db_manager.db.execute("PRAGMA journal_mode").fetchone()[0].lower() != "delete":
        raise RuntimeError("Unexpected database journal mode")

    vault_path = Path(db_manager.original_vault_path).resolve()

    with TemporaryDirectory(
        dir=vault_path.parent,
        prefix=".primelock-",
        suffix="-tmp"
    ) as temp:
        tmp_path = Path(temp).resolve()

        tmp_manifest_path = (Path(tmp_path) / "tmp_manifest.json").resolve()
        with tmp_manifest_path.open("w") as tmp_manifest:
            json.dump(manifest, tmp_manifest)

        tmp_vault_path = (Path(tmp_path) / "vault.tmp").resolve()
        with zipfile.ZipFile(tmp_vault_path, "w") as archive:
            archive.write(open_db_path, arcname="database.db")
            archive.write(tmp_manifest_path, arcname="manifest.json")

        # AI helped me with this
        with tmp_vault_path.open("r+b") as file:
            os.fsync(file.fileno())
            # file.fileno() returns file descriptor
            # os.fsync() asks os to synchronize the file with persistent storage

        validation.validate_vault(db_manager.db_key, tmp_vault_path)

        os.replace(tmp_vault_path, vault_path)

        # AI helped me with this
        fd = os.open(vault_path.parent, os.O_RDONLY | os.O_DIRECTORY)
        # os.open returns file descriptor, flags specify: read-only and directory
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
