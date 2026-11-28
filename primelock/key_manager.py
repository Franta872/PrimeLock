from constants import VaultManifest
from vault.vault_validation import validate_manifest
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import base64

class VaultSession:
    def __init__(self, manifest: VaultManifest, password: str) -> None:
        validate_manifest(manifest)

        self.manifest = manifest
        wrapped_key = manifest["wrapped_root_key"]

        wrapping_key = self.get_wrapping_key(password)

        vault_key = Fernet(wrapping_key).decrypt(wrapped_key.encode("ascii"))

        self.database_key = self.derive_hkdf(vault_key, b"database-encryption")

        file_key = self.derive_hkdf(vault_key, b"file-encryption")
        self.file_cipher = Fernet(file_key)

    def get_wrapping_key(self, password: str) -> bytes:
        kdf = Scrypt(
            salt=base64.urlsafe_b64decode(self.manifest["kdf"]["salt"]),
            length=32,
            n=self.manifest["kdf"]["n"],
            r=self.manifest["kdf"]["r"],
            p=self.manifest["kdf"]["p"]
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
