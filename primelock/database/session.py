from sqlcipher3 import dbapi2
from primelock.exceptions import *
from typing import TYPE_CHECKING, Literal
from primelock.database.validation import validate_item_name
if TYPE_CHECKING:
    from tempfile import TemporaryDirectory
    from main import App
from primelock.constants import DirectoryContentsType
from pathlib import Path

class DBSession:
    def __init__(self, database_key: bytes, vault_path: str, app: "App"):
        self.db_key = database_key
        self.path = vault_path
        self.app = app

        self.db = dbapi2.connect(self.path) # type: ignore
        try:
            self.tmp_folder: TemporaryDirectory | None = None
            self.original_vault_path: str | None = None
            
            self.db.execute(f"""PRAGMA key = "x'{self.db_key.hex()}'" """)
            self.db.execute("PRAGMA foreign_keys = ON")
            self.db.execute("PRAGMA journal_mode = DELETE")
            self.db.execute("SELECT count(*) FROM sqlite_schema").fetchone()

            # AI helped me with this
            self.db.create_function(
                "casefold",  # name
                1,  # number of arguments
                str.casefold,  # function
                deterministic=True  # same input -> same output
            )
        except Exception:
            self.db.close()
            raise


    def test(self) -> None:
        """temporary test"""
        self.create_folder("test1", 0)
        self.create_folder("test2", 0)
        self.create_folder("test3", 0)
        self.create_folder("test7", 3)
        self.create_folder("test4", 2)
        self.create_folder("test5", 2)
        self.create_folder("test6", 5)

    def get_contents(self, folder_id: int = 0) -> list[DirectoryContentsType]:
        """returns all the files and attributes from folder"""
        folder_id_query: tuple[int] | None = self.db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (folder_id,)).fetchone()
        if folder_id_query is None:
            raise FolderNotFoundInDBError

        self.db.row_factory = dbapi2.Row # type: ignore
        try:
            contents = list(
                map(
                    dict,
                    self.db.execute(
                        """
                        SELECT "id", "name", "size", "created", "modified", 
                               'file' AS "type"
                        FROM "files" 
                        WHERE "parent_id" = ?
                        """,
                        (folder_id,)
                        ).fetchall()
                    )
                )
            contents.extend(
                    map(
                        dict,
                        self.db.execute(
                        """
                        SELECT "f"."id", "f"."name", "f"."created", "f"."modified",
                               'folder' AS "type",
                               (
                                (
                                 SELECT count(*) FROM "folders"
                                 WHERE "parent_id" = "f"."id"
                                ) + (
                                 SELECT count(*) FROM "files"
                                 WHERE "parent_id" = "f"."id"
                                )
                               ) AS "size"
                        FROM "folders" AS "f" 
                        WHERE "parent_id" = ?
                        """, (folder_id,)
                        ).fetchall()
                    )
                )
            return contents  # type: ignore
        finally:
            self.db.row_factory = None

    def get_file_data(self, item_id: int) -> bytes:
        """returns contents of file as bytes"""
        file_data: tuple[bytes] | None = self.db.execute("""
            SELECT "data" FROM "files" 
            WHERE "id" = ?
            """, (item_id,)
        ).fetchone()
        if file_data is None:
            raise FileNotFoundInDBError

        return file_data[0]

    def create_folder(self, name: str, parent_id: int) -> None:
        validate_item_name(name)
        name = name.strip()

        # test if folder's parent folder exists
        if not self.db.execute('SELECT "id" FROM "FOLDERS" WHERE "id" = ?', (parent_id,)).fetchone():
            raise ValueError("parent doesn't exist")

        # test if the name is already occupied
        if self.is_name_occupied(name, parent_id):
            raise DuplicateNameError

        self.db.execute("""
        INSERT INTO "folders"
        ("name", "parent_id")
        VALUES(?, ?)
        """, (name, parent_id)
        )
        self.commit()

    def create_file(self, name: str, parent_id: int, data: bytes = b"", size: int = 0) -> None:
        validate_item_name(name)
        name = name.strip()

        # test if file's parent folder exists
        if not self.db.execute('SELECT "id" FROM "FOLDERS" WHERE "id" = ?', (parent_id,)).fetchall():
            raise ValueError("parent doesn't exist")

        # test if the name is already occupied
        self.db.row_factory = None
        if self.is_name_occupied(name, parent_id):
            raise DuplicateNameError

        self.db.execute("""
        INSERT INTO "files"
        ("name", "parent_id", "size", "data")
        VALUES(?, ?, ?, ?)
        """, (name, parent_id, size, data)
        )
        self.commit()

    def get_parent(self, id: int, item_type: Literal["file", "directory"]) -> int | None:
        """Return folder's or file's `parent_id` or `None` if there is no parent or if the item doesn't exist."""
        if type(id) is not int:
            return None

        self.db.row_factory = None
        if item_type == "file":
            parent_id = self.db.execute("""
            SELECT "parent_id" FROM "files"
            WHERE "id" = ?
            """, (id,)).fetchone()
        else:  # item_type == "directory"
            parent_id = self.db.execute("""
                    SELECT "parent_id" FROM "folders"
                    WHERE "id" = ?
                    """, (id,)
                ).fetchone()
        if parent_id is None or len(parent_id) != 1:
            return None
        return parent_id[0]

    def is_name_occupied(
            self, 
            name: str, 
            parent_id: int, 
            item_type: Literal["file", "directory", None] = None,
            item_id: int | None = None
            ) -> bool:
        """Check if file or folder is already in folder with passed folder id.
        Type and id can be passed in case of renaming an item."""
        self.db.row_factory = None

        # test if the **folder** name is already occupied
        found_folders: tuple[int] | None = self.db.execute("""
        SELECT "id" FROM "folders" 
        WHERE "parent_id" = ?
          AND casefold("name") = casefold(?) 
        """, (parent_id, name)).fetchone()
        if found_folders and not (item_id is not None and item_type == "directory" and item_id in found_folders):
            return True

        # test if the **file** name is already occupied
        found_files: tuple[int] | None = self.db.execute("""
        SELECT "id" FROM "files" 
        WHERE "parent_id" = ?
          AND casefold("name") = casefold(?)
        """, (parent_id, name)).fetchone()
        if found_files and not (item_id is not None and item_type == "file" and item_id in found_files):
            return True

        return False

    def delete_item(self, item_id: int, item_type: Literal["file", "directory"]) -> None:
        if item_type == "file":
            self.db.execute("""
            DELETE FROM "files"
            WHERE "id" = ?
            """, (item_id,))
        else:  # type == "directory"
            self.db.execute("""
            DELETE FROM "folders"
            WHERE "id" = ?
            """, (item_id,))

        self.commit()

    def rename_item(self, item_id: int, item_type: Literal["file", "directory"], new_name: str) -> None:
        validate_item_name(new_name)
        new_name = new_name.strip()

        if item_id <= 0:
            raise InvalidIDError

        if item_type == "file":
            if (parent_id := self.get_parent(item_id, "file")) is None:
                raise InvalidIDError
            if self.is_name_occupied(new_name, parent_id, "file", item_id):
                raise DuplicateNameError

            self.db.execute("""
            UPDATE "files"
            SET "name" = ?
            WHERE "id" = ?
            """, (new_name, item_id))
        else:  # type == "directory"
            if (parent_id := self.get_parent(item_id, "directory")) is None:
                raise InvalidIDError
            if self.is_name_occupied(new_name, parent_id, "directory", item_id):
                raise DuplicateNameError

            self.db.execute("""
            UPDATE "folders"
            SET "name" = ?
            WHERE "id" = ?
            """, (new_name, item_id))

        self.commit()

    def get_folder_path(self, folder_id: int) -> str: 
        # TODO: retrieve name and ID together instead of two separate lists

        if self.db.execute("""
        SELECT "name" FROM "folders"
        WHERE "id" = ?
        """, (folder_id,)).fetchone() is None:
            raise InvalidIDError

        if folder_id == 0:
            return "/"
        
        path_id_list: list[int] = [folder_id]

        while path_id_list[0] != 0:  # repeat until root
            if (parent := self.get_parent(path_id_list[0], "directory")) is None:
                raise InvalidIDError
            path_id_list.insert(0, parent)

        path_name_list: list[str] = []
        for item_id in path_id_list:
            if item_id == 0:
                path_name_list.append("")
                continue
            name: tuple[str] = self.db.execute("""
            SELECT "name" FROM "folders"
            WHERE "id" = ?
            """, (item_id,)).fetchone()
            if name is None or len(name) != 1:
                raise InvalidIDError
            path_name_list.append(name[0])

        return "/".join(path_name_list)
        
    def resolve_folder_path(self, path: str) -> int:
        path = path.strip()
        name_list: list[str] = []
        for item in path.split("/"):
            item = item.strip()
            if not item:
                continue
            name_list.append(item)

        id_list: list[int] = [0]  # [root]
        for i, item in enumerate(name_list):
            item_id: None | tuple[int] = self.db.execute("""
            SELECT "id" FROM "folders"
            WHERE "parent_id" = ?
                AND casefold("name") = casefold(?)
            """, (id_list[i], item)).fetchone()
            if item_id is None or len(item_id) != 1:
                raise InvalidPathError
            id_list.append(item_id[0])

        return id_list[-1]

    def save_file_data(self, file_id: int, data: bytes, size: int) -> None:
        file = self.db.execute("""
            SELECT "name" FROM "files"
            WHERE "id" = ?            
        """, (file_id,)).fetchone()
        if file is None or len(file) != 1:
            raise InvalidIDError

        self.db.execute("""
        UPDATE "files"
        SET "data" = ?, "size" = ? 
        WHERE "id" = ?
        """, (data, size, file_id))

        self.commit()

    def commit(self) -> None:
        self.db.commit()
        if self.app.vault_status == "saved":
            self.app.vault_status = "unsaved"

    def get_name(self, item_id: int, item_type: Literal["directory", "file"]) -> str:
        if item_type == "directory":
            item_name: tuple[str] | None = self.db.execute("""
            SELECT "name" FROM "folders"
            WHERE "id" = ?
            """, (item_id,)).fetchone()
        else:  # item_type == "file"
            item_name: tuple[str] | None = self.db.execute("""
            SELECT "name" FROM "files"
            WHERE "id" = ?
            """, (item_id,)).fetchone()

        if item_name is None:
            raise InvalidIDError
        return item_name[0]

    def exists(self, item_id: int, item_type: Literal["directory", "file"], throw_error: bool = True) -> None | bool:
        """**`throw_error == True`**: exists -> `None`; doesn't exist -> raise `InvalidIDError`
        **`throw_error == False`**: exists -> `True`; doesn't exist -> `False`"""
        if item_type == "directory" and \
        not self.db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (item_id,)).fetchone():
            if throw_error: raise InvalidIDError
            else: return False
        if item_type == "file" and \
        not self.db.execute('SELECT "id" FROM "files" WHERE "id" = ?', (item_id,)).fetchone():
            if throw_error: raise InvalidIDError
            else: return False
        if throw_error: return None
        else: return True

    def copy_item(self, item_id: int, item_type: Literal["directory", "file"], destination_dir_id: int) -> int:
        """Copy item to `destination_dir_id`. Folder will be copied without its contents. Return id of newly created item."""
        self.exists(destination_dir_id, "directory")
        self.exists(item_id, item_type)

        parent_id = self.get_parent(item_id, item_type)
        if parent_id is None: raise ValueError("root can't be copied")
        name = Path(self.get_name(item_id, item_type))
        stem = name.stem
        suffix = Path(name).suffix
        name = name.name
        num = 1
        while self.is_name_occupied(name, destination_dir_id):
            name = f"{stem}{suffix}({num})" if item_type == "directory" else f"{stem}({num}){suffix}"
            num += 1

        cursor = self.db.cursor()

        if item_type == "file":
            cursor.execute("""
            INSERT INTO "files" ("name", "size", "data", "created", "parent_id")
            SELECT ? AS "name", "size", "data", "created", ? AS "parent_id" FROM "files"
            WHERE "id" = ?
            """, (name, destination_dir_id, item_id))
            self.commit()
            if (new_id := cursor.lastrowid) is None:
                raise DatabaseError
            return new_id
        else:  # item_type == "directory"
            cursor.execute("""
            INSERT INTO "folders" ("name", "created", "parent_id")
            SELECT ? AS "name", "created", ? AS "parent_id" FROM "folders"
            WHERE "id" = ?
            """, (name, destination_dir_id, item_id))
            self.commit()
            if (new_id := cursor.lastrowid) is None:
                raise DatabaseError
            return new_id



# temporary test
if __name__ == "__main__":
    db = dbapi2.connect("test.db") # type: ignore
    db.row_factory = dbapi2.Row # type: ignore
    print(list(map(dict, db.execute('select * from "folders"').fetchall())))
    print(list(map(dict, db.execute('SELECT "id" FROM "folders"').fetchall())))

    db.row_factory = None
