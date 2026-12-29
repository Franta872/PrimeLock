from pathlib import Path
from primelock.key_manager import VaultSession
from primelock.database.session import DBSession
import os
from primelock.constants import VaultOpeningType, VaultManifestType
from primelock.exceptions import VaultError, ManifestError
from tempfile import TemporaryDirectory
import zipfile
import json
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from main import App

def open_vault(password: str, vault_path_str: str, app: "App") -> VaultOpeningType:
    vault_path = Path(vault_path_str)
    if not vault_path.exists():
        raise FileNotFoundError
    if vault_path.is_dir():
        raise IsADirectoryError
    if not os.access(vault_path, os.R_OK):
        raise PermissionError("Insufficient permissions for reading")

    tmp = TemporaryDirectory(
        dir=vault_path.parent,
        prefix=".primelock-",
        suffix="-tmp",
        delete=False
    )
    try:
        with zipfile.ZipFile(vault_path) as zip:
            if (error_file := zip.testzip()) is not None:
                raise zipfile.BadZipFile(f"{error_file} could not be read")
            filelist = zip.filelist
            if {file.filename for file in filelist} != {"manifest.json", "database.db"}:
                raise VaultError("Invalid files in the vault file")
            zip.extractall(tmp.name)

        tmp_manifest_path = (Path(tmp.name) / "manifest.json").absolute()
        manifest_str = tmp_manifest_path.read_text("utf-8")
        try:
            manifest: VaultManifestType = json.loads(manifest_str)
        except json.JSONDecodeError:
            raise ManifestError("Invalid manifest file in the vault")

        os.remove(tmp_manifest_path)

        key_manager = VaultSession(manifest, password)
        tmp_vault_path = (Path(tmp.name) / "database.db").absolute()
        db_manager = DBSession(key_manager.db_key, str(tmp_vault_path), app)
        db_manager.tmp_folder = tmp
    except Exception:
        tmp.cleanup()
        raise

    return VaultOpeningType(
        vault_session = key_manager,
        db_session = db_manager
    )
