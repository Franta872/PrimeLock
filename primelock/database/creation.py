from sqlcipher3 import dbapi2
from pathlib import Path
import json
import zipfile
from tempfile import TemporaryDirectory
from primelock.database import validation
import os
from primelock.constants import VaultManifestType, INVALID_CHARS
from primelock.exceptions import InvalidNameError

def check_filename(name: str) -> bool:
    name = name.strip()
    if any(char in name for char in INVALID_CHARS) or \
        not name or \
        name in (".", ".."):
        return False
    return True

def create_vault(db_key: bytes, str_vault_path: str, manifest: VaultManifestType) -> None:
    if len(db_key) != 32:
        raise ValueError(f"database is {len(db_key)} bytes long. It should be 32 bytes.")
    # path of the vault file
    vault_path = Path(str_vault_path)
    if not check_filename(vault_path.name.removesuffix(".vault")):
        raise InvalidNameError
    
    if vault_path.exists() or vault_path.is_symlink():
        raise FileExistsError(f"Path already occupied: {vault_path}")

    with TemporaryDirectory(
        dir=vault_path.parent,
        prefix=".primelock-",
        suffix="-tmp"
    ) as temp:
        temp_path = Path(temp)

        # creating database
        db_path = temp_path / "database.db"
        db = dbapi2.connect(str(db_path.resolve())) # type: ignore
        db.execute(f"""PRAGMA key = "x'{db_key.hex()}'" """)
        db.execute("PRAGMA foreign_keys = ON")
        try:
            db.executescript(
                    (
                        Path(__file__).resolve().parent / "schema.sql"
                        ).read_text(encoding="utf-8")
                )
        finally:
            db.close()

        # creating manifest
        json_path = temp_path / "manifest.json"

        with open(json_path, mode="w") as json_file:
            json.dump(manifest, json_file)

        # creating test archive
        temp_vault_path = temp_path / "vault_folder"
        os.mkdir(temp_vault_path)
        temp_vault_file = temp_vault_path / "vault.tmp"
        with zipfile.ZipFile(temp_vault_file, "w") as zip:
            zip.write(db_path.resolve(), arcname="database.db")
            zip.write(json_path.resolve(), arcname="manifest.json")

        # validation of created vault
        validation.validate_vault(db_key, temp_vault_file)

        os.link(temp_vault_file, vault_path)



# this is only for testing and NO for real use
if __name__ == "__main__":
    from sys import argv
    create_vault(bytes(range(32)), argv[1], {"test": "(:"}) # type: ignore