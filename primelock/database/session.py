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

    def get_contents(self, folder_id: int = 0) -> tuple[dict, ...]:
        """returns all the files and attributes from folder"""
        folder_id_query: tuple[int] | None = self.db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (folder_id,)).fetchone()
        if folder_id_query is None:
            raise FolderNotFoundInDBError

        self.db.row_factory = dbapi2.Row # type: ignore
        try:
            return tuple(
                map(
                    dict,
                    self.db.execute(
                        """
                        SELECT "id", "name", "extension", "created", "modified" 
                        FROM "files" 
                        WHERE "parent_id" = ?
                        """,
                        (folder_id,)
                        ).fetchall()
                    )
                )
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


# temporary test
if __name__ == "__main__":
    db = dbapi2.connect("test.db") # type: ignore
    db.row_factory = dbapi2.Row # type: ignore
    print(db.execute("select * from folders").fetchone().keys())
    print(list(map(dict, db.execute("select * from folders").fetchall())))
    print(db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (0,)).fetchone())
    db.row_factory = None
    print(db.execute("select * from folders").fetchall())
