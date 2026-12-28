-- SQLite schema for the application

-- create folders table
CREATE TABLE IF NOT EXISTS "folders" (
    "id" INTEGER PRIMARY KEY,
    "name" TEXT CHECK ("name" <> '') NOT NULL,
    "parent_id" INTEGER
        REFERENCES "folders"("id")
        ON DELETE CASCADE,
    "created" TEXT DEFAULT CURRENT_TIMESTAMP,
    "modified" TEXT DEFAULT CURRENT_TIMESTAMP,

    UNIQUE("name", "parent_id")
);

-- add default root folder
INSERT INTO "folders" ("id", "name", "parent_id")
VALUES(0, 'root', NULL)
ON CONFLICT("id") DO NOTHING;

-- prevention from deleting root folder
CREATE TRIGGER IF NOT EXISTS "check_deletion_not_root"
BEFORE DELETE ON "folders"
WHEN OLD."id" = 0
BEGIN
    SELECT RAISE(ABORT, 'Root deletion is forbidden');
END;

-- create trigger that prevents duplicate names with files
CREATE TRIGGER IF NOT EXISTS "check_folder_name_on_insert"
BEFORE INSERT ON "folders"
WHEN EXISTS (
    SELECT 1 FROM "files"
    WHERE "files"."name" = NEW."name"
        AND "files"."parent_id" IS NEW."parent_id"
)
BEGIN
    SELECT RAISE(ABORT, 'Name already exists');
END;

-- prevent name conflicts when renaming or moving folders
CREATE TRIGGER IF NOT EXISTS "check_folder_name_on_update"
BEFORE UPDATE OF "name", "parent_id" ON "folders"
WHEN EXISTS (
    SELECT 1 FROM "files"
    WHERE "files"."name" = NEW."name"
        AND "files"."parent_id" IS NEW."parent_id"
)
BEGIN
    SELECT RAISE(ABORT, 'Name already exists');
END;

-- add timestamp on folder update
CREATE TRIGGER IF NOT EXISTS "update_folder_timestamp"
AFTER UPDATE ON "folders"
FOR EACH ROW
BEGIN
    UPDATE "folders"
    SET "modified" = CURRENT_TIMESTAMP
    WHERE "id" = NEW."id";
END;


-- create files table
CREATE TABLE IF NOT EXISTS "files" (
    "id" INTEGER PRIMARY KEY,
    "name" TEXT CHECK ("name" <> '') NOT NULL,
    "parent_id" INTEGER NOT NULL
        REFERENCES "folders"("id")
        ON DELETE CASCADE,
    "size" INTEGER NOT NULL,
    "created" TEXT DEFAULT CURRENT_TIMESTAMP,
    "modified" TEXT DEFAULT CURRENT_TIMESTAMP,
    "data" BLOB NOT NULL, -- encrypted data

    UNIQUE("name", "parent_id")
);

-- AI helped me write this statement
-- create trigger that prevents duplicate names with folders
CREATE TRIGGER IF NOT EXISTS "check_file_name_on_insert"
BEFORE INSERT ON "files"
WHEN EXISTS (
    SELECT 1 FROM "folders"
    WHERE "folders"."name" = NEW."name"
      AND "folders"."parent_id" IS NEW."parent_id"
)
BEGIN
    SELECT RAISE(ABORT, 'Name already exists');
END;

-- prevent name conflicts when renaming or moving files
CREATE TRIGGER IF NOT EXISTS "check_file_name_on_update"
BEFORE UPDATE OF "name", "parent_id" ON "files"
WHEN EXISTS (
    SELECT 1 FROM "folders"
    WHERE "folders"."name" = NEW."name"
      AND "folders"."parent_id" IS NEW."parent_id"
)
BEGIN
    SELECT RAISE(ABORT, 'Name already exists');
END;

-- add timestamp on file update
CREATE TRIGGER IF NOT EXISTS "update_file_timestamp"
AFTER UPDATE ON "files"
FOR EACH ROW
BEGIN
    UPDATE "files"
    SET "modified" = CURRENT_TIMESTAMP
    WHERE "id" = NEW."id";
END;

-- settings table
CREATE TABLE IF NOT EXISTS "settings" (
    "id" PRIMARY KEY CHECK("id" = 1),
    "vault_name" TEXT NOT NULL DEFAULT 'My Vault',
    "theme" TEXT NOT NULL DEFAULT 'dark'
);

-- insert default row
INSERT INTO "settings" ("id")
VALUES(1)
ON CONFLICT DO NOTHING;
