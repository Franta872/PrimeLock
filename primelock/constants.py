from typing import Literal, TypedDict

class KDFType(TypedDict):
    name: Literal["scrypt"]
    salt: str
    n: int
    r: int
    p: int

class VaultManifest(TypedDict):
    """format of vault's manifest.json"""
    format_version: Literal[1]
    kdf: KDFType
    wrapped_root_key: str


MIN_PASSWORD_LENGTH = 6
