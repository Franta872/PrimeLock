# PrimeLock 🔐

**PrimeLock** is an experimental desktop application for managing files inside encrypted vaults, written in Python.

The project aims to combine an intuitive, file-explorer-style interface with cryptographic techniques for protecting files and managing encryption keys.

PrimeLock is being developed as my final project for [Harvard's CS50x: Introduction to Computer Science](https://cs50.harvard.edu/x/).

## Project status

**In development.** PrimeLock is currently in the planning and prototyping stage. The architecture described below represents the intended design and may change during implementation.

The application is not yet suitable for storing important or irreplaceable files.

## Planned features

- Create, open and manage encrypted file vaults.
- Import, organize, export and delete files through a desktop GUI.
- Store multiple files inside a single portable vault archive.
- Encrypt the database using SQLCipher.
- Encrypt individual file contents using authenticated encryption.
- Unlock vaults using a master password.
- Change the master password without re-encrypting every file.
- Save vault changes explicitly and support encrypted backups.

## Planned architecture

A PrimeLock vault will be stored as a single archive containing:

- `manifest.json`: Public metadata required to unlock the vault, including a salt, key-derivation parameters and an encrypted root key.
- `database.db`: A SQLCipher-encrypted SQLite database containing file information and encrypted file contents.

The planned cryptographic design separates password-based key derivation from the encryption keys used to protect data.

1. **Scrypt** derives a wrapping key from the user's master password.
2. **Fernet** uses that wrapping key to unlock a randomly generated vault root key.
3. **HKDF** derives separate database and file-encryption keys from the root key.
4. **SQLCipher** protects the SQLite database.
5. **Fernet** provides an additional authenticated encryption layer for individual file contents.

This design is intended to make password changes possible without re-encrypting every file.

The desktop interface is planned to use **CustomTkinter**.

## Background

PrimeLock began as an idea for an Apple Shortcuts application. After experimenting with that approach, I decided to rebuild the concept as a Python desktop application with a more flexible architecture.

The project also serves as a way to apply concepts learned from CS50x, CS50 Cybersecurity and CS50 SQL.

## Documentation

The project's GitHub Wiki will contain architecture diagrams, database design notes, cryptographic explanations and documentation of important implementation decisions.

## Security notice

PrimeLock is an educational project, not an independently audited security product.

Encryption libraries will be used instead of implementing cryptographic algorithms from scratch. Nevertheless, correct encryption alone does not guarantee a secure or reliable application.

**Do not use development versions of PrimeLock as the sole storage location for important files.**
