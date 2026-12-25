from sqlcipher3 import dbapi2
from primelock.exceptions import FolderNotFoundInDBError, FileNotFoundInDBError
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from tempfile import TemporaryDirectory

class DBSession:
    def __init__(self, database_key: bytes, vault_path: str):
        self.db_key = database_key
        self.path = vault_path

        self.db = dbapi2.connect(self.path) # type: ignore
        try:
            self.tmp_folder: TemporaryDirectory | None = None
            
            self.db.execute(f"""PRAGMA key = "x'{self.db_key.hex()}'" """)
            self.db.execute("PRAGMA foreign_keys = ON")
            self.db.execute("SELECT count(*) FROM sqlite_schema").fetchone()
        except Exception:
            self.db.close()
            raise

        self.create_folder("test1", 0)
        self.create_folder("test2", 0)
        self.create_folder("test3", 0)
        self.create_folder("test4", 2)
        self.create_folder("test5", 2)
        self.create_folder("test6", 5)


    def get_contents(self, folder_id: int = 0) -> list[dict]:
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
                        SELECT "id", "name", "extension", "created", "modified", 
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
                        SELECT "id", "name", "created", "modified",
                               'folder' AS "type"
                        FROM "folders"
                        WHERE "parent_id" = ?
                        """, (folder_id,)
                        ).fetchall()
                    )
                )
            return contents
        finally:
            self.db.row_factory = None

    def get_file(self, id: int) -> bytes:
        """returns contents of file as bytes"""
        file_id_query: tuple[int] | None = self.db.execute(
            'SELECT "id" FROM "files" WHERE "id" = ?', (id,)
            ).fetchone()
        if file_id_query is None:
            raise FileNotFoundInDBError

        if (data := self.db.execute('SELECT "data" FROM "files" WHERE "id" = ?', (id,)).fetchone()) is None:
            raise FileNotFoundInDBError
        return data[0]

    def create_folder(self, name: str, parent_id: int) -> None:
        # test if folder parent folder exists
        if not self.db.execute('SELECT "id" FROM "FOLDERS" WHERE "id" = ?', (parent_id,)).fetchall():
            raise ValueError("parent doesn't exist")

        # test if the name is already occupied
        self.db.row_factory = None
        if self.db.execute("""
        SELECT "name" FROM "folders" 
        WHERE "parent_id" = ?
          AND "name" = ? 
        """, (parent_id, name)).fetchall():
            raise ValueError("name already exists")


        self.db.execute("""
        INSERT INTO "folders"
        ("name", "parent_id")
        VALUES(?, ?)
        """, (name, parent_id)
        )
        self.db.commit()

# temporary test
if __name__ == "__main__":
    db = dbapi2.connect("test.db") # type: ignore
    db.row_factory = dbapi2.Row # type: ignore
    print(list(map(dict, db.execute('select * from "folders"').fetchall())))
    print(list(map(dict, db.execute('SELECT "id" FROM "folders"').fetchall())))

    db.row_factory = None
