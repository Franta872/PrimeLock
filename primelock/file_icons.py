FILE_TYPES: dict[str, dict[str, set[str]]] = {
    "text": {
        "Plain text": {"txt", "text"},
        "Markdown": {"md", "markdown"},
        "Log file": {"log"},
        "Rich text": {"rtf"},
        "LaTeX": {"tex"},
    },

    "pdf": {
        "PDF document": {"pdf"},
    },

    "document": {
        "Microsoft Word": {"doc", "docx", "docm", "dotx"},
        "OpenDocument Text": {"odt", "ott"},
        "Apple Pages": {"pages"},
        "E-book": {"epub", "mobi", "azw", "azw3"},
    },

    "spreadsheet": {
        "Microsoft Excel": {"xls", "xlsx", "xlsm", "xlsb"},
        "OpenDocument Spreadsheet": {"ods", "ots"},
        "Apple Numbers": {"numbers"},
        "CSV": {"csv"},
        "TSV": {"tsv"},
    },

    "presentation": {
        "Microsoft PowerPoint": {"ppt", "pptx", "pptm", "pps", "ppsx"},
        "OpenDocument Presentation": {"odp", "otp"},
    },

    "image": {
        "JPEG": {"jpg", "jpeg", "jpe"},
        "PNG": {"png", "apng"},
        "GIF": {"gif"},
        "WebP": {"webp"},
        "SVG": {"svg", "svgz"},
        "Bitmap": {"bmp", "dib"},
        "TIFF": {"tiff", "tif"},
        "HEIF": {"heif", "heic"},
        "AVIF": {"avif"},
        "Icon": {"ico", "icns"},
        "RAW photograph": {
            "raw", "dng", "cr2", "cr3", "nef", "arw", "raf"
        },
        "Photoshop": {"psd", "psb"},
        "GIMP": {"xcf"},
    },

    "audio": {
        "MP3 audio": {"mp3"},
        "WAV audio": {"wav"},
        "FLAC audio": {"flac"},
        "AAC audio": {"aac"},
        "MPEG-4 audio": {"m4a"},
        "OGG audio": {"ogg", "oga"},
        "Opus audio": {"opus"},
        "MIDI": {"mid", "midi"},
        "Windows Media Audio": {"wma"},
        "AIFF audio": {"aiff", "aif"},
        "Audiobook": {"m4b"},
        "Apple Lossless": {"alac"},
    },

    "video": {
        "MPEG-4 video": {"mp4", "m4v"},
        "Matroska video": {"mkv"},
        "QuickTime video": {"mov"},
        "AVI video": {"avi"},
        "WebM video": {"webm"},
        "MPEG video": {"mpeg", "mpg"},
        "Windows Media Video": {"wmv"},
        "Flash video": {"flv"},
        "Transport stream": {"mts", "m2ts"},
        "3GP video": {"3gp", "3g2"},
        "Subtitles": {"srt", "vtt", "ass", "ssa"},
    },

    "archive": {
        "ZIP archive": {"zip"},
        "RAR archive": {"rar"},
        "7-Zip archive": {"7z"},
        "TAR archive": {"tar"},
        "Gzip archive": {"gz", "tgz"},
        "Bzip2 archive": {"bz2", "tbz2"},
        "XZ archive": {"xz", "txz"},
        "Zstandard archive": {"zst"},
        "Java archive": {"jar"},
    },

    "code": {
        "Python": {"py", "pyw", "pyi", "pyc"},
        "C": {"c", "h"},
        "C++": {"cpp", "cc", "cxx", "hpp", "hxx"},
        "C#": {"cs"},
        "Java": {"java", "class"},
        "JavaScript": {"js", "mjs", "cjs", "jsx"},
        "TypeScript": {"ts", "tsx"},
        "HTML": {"html", "htm"},
        "CSS": {"css", "scss", "sass", "less"},
        "PHP": {"php"},
        "Rust": {"rs"},
        "Go": {"go"},
        "Swift": {"swift"},
        "Ruby": {"rb"},
        "Kotlin": {"kt", "kts"},
        "Dart": {"dart"},
        "Lua": {"lua"},
        "Assembly": {"asm", "s"},
        "SQL": {"sql"},
        "Bash": {"sh", "bash"},
        "PowerShell": {"ps1", "psm1"},
        "Batch": {"bat", "cmd"},
        "Lean": {"lean"},
        "R": {"r"},
        "Perl": {"pl", "pm"},
        "Haskell": {"hs"},
        "Scala": {"scala"},
        "Elixir": {"ex", "exs"},
        "Erlang": {"erl"},
        "Visual Basic": {"vb"},
        "Jupyter Notebook": {"ipynb"},
    },

    "data": {
        "JSON": {"json", "jsonl"},
        "XML": {"xml"},
        "YAML": {"yaml", "yml"},
        "TOML": {"toml"},
        "Configuration": {"ini", "cfg", "conf"},
        "Database": {"db", "sqlite", "sqlite3"},
        "Parquet": {"parquet"},
        "Generic data": {"dat", "data"},
    },

    "executable": {
        "Windows executable": {"exe", "com"},
        "Windows installer": {"msi", "msix"},
        "Debian package": {"deb"},
        "RPM package": {"rpm"},
        "Android application": {"apk"},
        "Apple application archive": {"ipa"},
        "AppImage": {"appimage"},
    },

    "system": {
        "Dynamic library": {"dll", "so", "dylib"},
        "System driver": {"sys"},
        "Binary file": {"bin"},
        "Disk image": {"iso", "img", "dmg"},
        "Virtual disk": {
            "vmdk", "vdi", "vhd", "vhdx", "qcow2"
        },
        "Windows shortcut": {"lnk"},
        "Linux desktop launcher": {"desktop"},
    },

    "security": {
        "PrimeLock vault": {"vault"},
        "Certificate": {"crt", "cer", "der"},
        "Cryptographic material": {
            "pem", "key", "p12", "pfx"
        },
        "OpenPGP file": {"gpg", "asc", "pgp"},
    },

    "font": {
        "TrueType font": {"ttf"},
        "OpenType font": {"otf"},
        "Web font": {"woff", "woff2"},
    },

    "model": {
        "3D model": {"stl", "obj", "fbx", "glb", "gltf"},
        "Blender project": {"blend"},
        "CAD drawing": {"dwg", "dxf"},
        "STEP model": {"step", "stp"},
    },

    "unknown": {
        "Email": {"eml", "msg", "mbox"},
        "Calendar": {"ics"},
        "Contact": {"vcf"},
        "Backup": {"bak", "backup"},
        "Temporary file": {"tmp", "temp"},
        "Torrent": {"torrent"},
    },
}

from primelock.constants import FileType
from primelock.images import get_image
from pathlib import Path

def get_item_type(item_name: str, directory: bool = False) -> FileType:
    if directory:
        return FileType(
            name=item_name,
            stem=item_name,
            extension="",
            icon_category="folder",
            description="folder",
            image=get_image("folder", width=22, height=22, file_icon=True, image_tk=True)  # type: ignore
        )
    else:
        icon_category = "unknown"
        file_description = "file"
        file_stem = Path(item_name).stem
        file_extension = Path(item_name).suffix.removeprefix(".").lower()

        for category in FILE_TYPES.keys():
            for description in FILE_TYPES[category]:
                    if file_extension in FILE_TYPES[category][description]:
                        icon_category = category
                        file_description = description

        return FileType(
            name=item_name,
            stem=file_stem,
            extension=file_extension,
            icon_category=icon_category,
            description=file_description,
            image=get_image(icon_category, width=22, height=22, file_icon=True, image_tk=True)  # type: ignore
        )


if __name__ == "__main__":
    print(get_item_type("test.test.test...PY"))
