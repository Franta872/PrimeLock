-- SQLite schema for the application

CREATE TABLE IF NOT EXISTS "folders" (
    "id" INTEGER PRIMARY KEY,
    "name" TEXT CHECK ("name" <> '') NOT NULL,
    "parent_id" INTEGER
        REFERENCES "folders"("id"),
    "created" TEXT DEFAULT CURRENT_TIMESTAMP,
    "modified" TEXT DEFAULT CURRENT_TIMESTAMP,

    UNIQUE("name", "parent_id")
);

INSERT INTO "folders" ("id", "name", "parent_id")
VALUES(0, 'root', NULL)
ON CONFLICT("id") DO NOTHING;

CREATE TRIGGER IF NOT EXISTS "update_folder_timestamp"
AFTER UPDATE ON "folders"
FOR EACH ROW
BEGIN
    UPDATE "folders"
    SET "modified" = CURRENT_TIMESTAMP
    WHERE "id" = NEW."id";
END;


CREATE TABLE IF NOT EXISTS "files" (
    "id" INTEGER PRIMARY KEY,
    "name" TEXT CHECK ("name" <> '') NOT NULL,
    "extension" TEXT,
    "parent_id" INTEGER NOT NULL
        REFERENCES "folders"("id"),
    "created" TEXT DEFAULT CURRENT_TIMESTAMP,
    "modified" TEXT DEFAULT CURRENT_TIMESTAMP,
    "data" BLOB NOT NULL, -- encrypted data

    UNIQUE("name", "extension", "parent_id")
);

CREATE TRIGGER IF NOT EXISTS "update_file_timestamp"
AFTER UPDATE ON "files"
FOR EACH ROW
BEGIN
    UPDATE "files"
    SET "modified" = CURRENT_TIMESTAMP
    WHERE "id" = NEW."id";
END;


CREATE TABLE IF NOT EXISTS "settings" (
    "id" PRIMARY KEY CHECK("id" = 1),
    "vault_name" TEXT NOT NULL DEFAULT 'My Vault',
    "theme" TEXT NOT NULL DEFAULT 'dark'
);

INSERT INTO "settings" ("id")
VALUES(1)
ON CONFLICT DO NOTHING;
