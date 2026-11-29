from pathlib import Path
import zipfile
from sqlcipher3 import dbapi2
from primelock.exceptions import DatabaseKeyError, IntegrityCheckError

def validate_vault(
        db_key: bytes, 
        path_to_tmp_vault: Path, 
        verify_invalid_key: bool = False
        ) -> None:
    with zipfile.ZipFile(path_to_tmp_vault) as zip:
        # test for corrupted zip
        if zip.testzip() is not None:
            raise zipfile.BadZipFile
        zip.extractall(path_to_tmp_vault.parent)

    try:
        # first db connection
        db1 = dbapi2.connect(str(path_to_tmp_vault.resolve().parent / "database.db")) # type: ignore
        db1.execute("PRAGMA foreign_keys = ON")

        # testing correct key
        db1.execute(f"""PRAGMA key = "x'{db_key.hex()}'" """)

        try:
            # SQLCipher's integrity check
            if db1.execute("PRAGMA cipher_integrity_check").fetchall():
                raise IntegrityCheckError
    
            db1.execute('SELECT count(*) FROM "settings"').fetchone()
        except dbapi2.DatabaseError: # type: ignore
            raise DatabaseKeyError
    finally:
        db1.close()

    if verify_invalid_key:
        # testing invalid key
        # ensuring the invalid key is well... invalid
        if db_key == (invalid_key := bytes(range(32))):
            invalid_key = bytes(range(31, -1, -1))

        try:
            db2 = dbapi2.connect(str(path_to_tmp_vault.resolve().parent / "database.db")) # type: ignore
            db2.execute("PRAGMA foreign_keys = ON")
            db2.execute("PRAGMA cipher_log_level = NONE")
            db2.execute(f"""PRAGMA key = "x'{invalid_key.hex()}'" """)
        finally:
            db2.close()
        
        try:
            db2.execute('SELECT count(*) FROM "settings"').fetchone()
        except dbapi2.DatabaseError: # type: ignore
            pass # this should happen
        else:
            raise DatabaseKeyError("Database accepted invalid key")
        finally:
            db2.close()

from primelock.constants import VaultManifest, KDFType
from primelock.exceptions import ManifestError

def validate_manifest(manifest: VaultManifest) -> None:
    if not isinstance(manifest, dict):
        raise ManifestError

    # outer values in dict
    if set(manifest) != {"format_version", "kdf", "wrapped_root_key"} or \
       type(manifest.get("format_version")) is not int or \
       manifest.get("format_version", None) != 1 or \
       type(manifest.get("wrapped_root_key")) is not str or \
       type(manifest.get("kdf")) is not dict:
        raise ManifestError

    # inner values in dict
    inner: KDFType = manifest.get("kdf")
    if set(inner) != {"name", "salt", "n", "r", "p"} or \
       inner.get("name", None) != "scrypt" or \
       type(inner.get("salt")) is not str or \
       type(inner.get("n")) is not int or \
       type(inner.get("r")) is not int or \
       type(inner.get("p")) is not int or \
       inner.get("n") <= 0 or \
       inner.get("r") <= 0 or \
       inner.get("p") <= 0:
        raise ManifestError
       
