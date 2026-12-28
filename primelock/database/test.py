from primelock.database.validation import validate_item_name
from primelock.exceptions import InvalidNameError

VALID_NAMES = [
    "test",
    "test.txt",
    "Test.TXT",
    "my file.txt",
    "my  file.txt",
    "report.final.pdf",
    "archive.tar.gz",
    "README",
    ".gitignore",
    ".hidden",
    "123",
    "file_name",
    "file-name",
    "-test",
    "test (1).txt",
    "příliš žluťoučký kůň.txt",
    "日本語.txt",
    "🔒.txt",
    "COM10",
    "LPT10",
    "CONSOLE.txt",
    "auxiliary.txt",
    "file+.txt",
    "file@home.txt",
]
INVALID_NAMES = [
    "",
    " ",
    "   ",
    ".",
    "..",
    "...",
    "test.",
    "test.txt.",

    "file/name.txt",
    "file\\name.txt",
    "file:name.txt",
    'file"name.txt',
    "file<name.txt",
    "file>name.txt",
    "file|name.txt",
    "file?name.txt",
    "file*name.txt",

    "file\x00name",
    "file\nname",
    "file\tname",
    "file\rname",
    "file\x01name",

    "../test.txt",
    "../../test.txt",
    "/etc/passwd",
    "C:\\Windows",

    "CON",
    "con.txt",
    "Con.pdf",
    "PRN",
    "AUX.txt",
    "NUL.tar.gz",
    "CONIN$",
    "CONOUT$",
    "COM1",
    "com9.txt",
    "COM¹.txt",
    "COM²",
    "COM³",
    "LPT1",
    "lpt9.txt",
    "LPT¹",
    "LPT²",
    "LPT³.txt",
    "CON .txt",
]

for valid_name in VALID_NAMES:
    try:
        validate_item_name(valid_name)
    except InvalidNameError:
        raise AssertionError(f"Valid name rejected: {valid_name}")

for invalid_name in INVALID_NAMES:
    try:
        validate_item_name(invalid_name)
    except InvalidNameError:
        pass
    else:
        raise AssertionError(f"Invalid name is accepted: {invalid_name}")
