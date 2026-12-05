from primelock.constants import VaultManifestType
from primelock.database.validation import validate_manifest
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import base64
import os

class VaultSession:
    def __init__(self, manifest: VaultManifestType, password: str) -> None:
        validate_manifest(manifest)

        self.manifest = manifest
        wrapped_key = manifest["wrapped_root_key"]

        wrapping_key = self.get_wrapping_key(
            password,
            salt=self.manifest["kdf"]["salt"],
            n=self.manifest["kdf"]["n"],
            r=self.manifest["kdf"]["r"],
            p=self.manifest["kdf"]["p"]
            )

        vault_key = Fernet(wrapping_key).decrypt(wrapped_key.encode("ascii"))

        self.db_key = self.derive_hkdf(vault_key, b"database-encryption")

        file_key = base64.urlsafe_b64encode(self.derive_hkdf(vault_key, b"file-encryption"))
        self.file_cipher = Fernet(file_key)

    @staticmethod
    def get_wrapping_key(
            password: str,
            salt: str,
            n: int,
            r: int,
            p: int
            ) -> bytes:
        kdf = Scrypt(
            salt=base64.urlsafe_b64decode(salt),
            length=32,
            n=n,
            r=r,
            p=p
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))

    @staticmethod
    def derive_hkdf(key: bytes, info: bytes) -> bytes:
        return HKDF(
            algorithm=SHA256(),
            length=32,
            salt=None,
            info=info
        ).derive(key)

    def decrypt(self, file: bytes) -> bytes:
        return self.file_cipher.decrypt(file)

    def encrypt(self, file: bytes) -> bytes:
        return self.file_cipher.encrypt(file)


def create_manifest(password: str) -> VaultManifestType:
    salt = base64.urlsafe_b64encode(os.urandom(32)).decode("ascii")
    n = 16384 # I'll edit this later
    r = 8
    p = 1
    root_key = os.urandom(32)
    wrapping_key = VaultSession.get_wrapping_key(
        password,
        salt=salt,
        n=n,
        r=r,
        p=p
    )
    wrapped_root_key = Fernet(wrapping_key).encrypt(root_key)
    return {
        "format_version": 1,
        "kdf": {
          "name": "scrypt",
          "salt": salt,
          "n": n,
          "r": r,
          "p": p
        },
        "wrapped_root_key": wrapped_root_key.decode("ascii")
    }
