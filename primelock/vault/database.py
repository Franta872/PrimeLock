from sqlcipher3 import dbapi2
from exceptions import FolderNotFoundInDBError, FileNotFoundInDBError

class DB:
    def __init__(self, database_key: bytes, path: str):
        self.db_key = database_key
        self.path = path

        self.db = dbapi2.connect(path) # type: ignore
        
        self.db.execute(f"""PRAGMA key = "x'{self.db_key.hex()}'" """)
        self.db.execute("SELECT count(*) FROM sqlite_schema").fetchone()

    def get_contents(self, id: int = 0) -> tuple[dict, ...]:
        folder_id_query: tuple[int] | None = self.db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (id,)).fetchone()
        if folder_id_query is None:
            raise FolderNotFoundInDBError

        self.db.row_factory = dbapi2.Row # type: ignore
        try:
            return tuple(
                map(
                    dict,
                    self.db.execute(
                        'SELECT * FROM "folders" WHERE "id" = ?',
                        (id,)
                        ).fetchall()
                    )
                )
        finally:
            self.db.row_factory = None

    def get_file(self, id: int) -> bytes:
        file_id_query: tuple[int] | None = self.db.execute(
            'SELECT "id" FROM "files" WHERE "id" = ?', (id,)
            ).fetchone()
        if file_id_query is None:
            raise FileNotFoundInDBError

        return self.db.execute('SELECT "data" FROM "files" WHERE "id" = ?', (id,)).fetchone()


# temporary test
if __name__ == "__main__":
    db = dbapi2.connect("test.db") # type: ignore
    db.row_factory = dbapi2.Row # type: ignore
    print(db.execute("select * from folders").fetchone().keys())
    print(list(map(dict, db.execute("select * from folders").fetchall())))
    print(db.execute('SELECT "id" FROM "folders" WHERE "id" = ?', (0,)).fetchone())
    db.row_factory = None
    print(db.execute("select * from folders").fetchall())
