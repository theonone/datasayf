# Datasayf

**Datasayf** is a desktop application for securely storing files and sensitive information in encrypted vaults.

Each vault is an independent directory containing encrypted data and metadata. Access to a vault is protected by a password, which is used to derive the key needed to access its encrypted metadata.

## Getting Started

### Requirements

- Python 3.10 or newer.
- pip.
- Git.
- Linux/MacOS (may not work on Windows)

### Installation

Get the code to your machine via git, download, or whatever.

Navigate to the source directory:

```bash
cd src
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Running

From inside the `src/` directory, run:

```bash
python -m gui.main
```

The application should launch with the vault library screen.


## Features

- Create and manage independent vaults.
- Securely store files using encryption.
- Export and decrypt stored files.
- Conveniently transfer vaults via zipping

## How it works

Datasayf uses a directory-based storage model. Each vault is represented by its own directory containing metadata files and encrypted file contents.

A typical vault has the following structure:

```text
MyVault/
├── .pubinfo
├── .privinfo
├── .findex
└── content/
    ├── <encrypted-file-1>
    ├── <encrypted-file-2>
    └── ...
└── trash/
    ├── <deleted-file-1>
    ├── <deleted-file-2>
    └── ...
```

Vaults are being searched for in the `Vault directory`, which can be specified in the top text input of the home screen. 

### Vault metadata

Each metadata file serves a different purpose:

| File | Description |
|---|---|
| `.pubinfo` | Public, unencrypted vault information, including the password derivation salt and vault owner. |
| `.privinfo` | Encrypted private vault metadata, including the master encryption key and timestamps. |
| `.findex` | Encrypted index containing information about stored files. |
| `content/` | Contains the encrypted files. |
| `trash/` | Trash bin of the vault |


### Encryption model

Each vault has its own randomly generated master encryption key.

The user's password is processed through a key derivation function using a randomly generated salt. The resulting key is used to encrypt and decrypt `.privinfo`, which contains the master encryption key.

The master key is then used to encrypt and decrypt individual files and the file index.

### File storage

When a file is added to a vault:

1. The application reads the source file.
2. A unique identifier is generated for the file.
3. The file contents are encrypted using the vault's master key.
4. The encrypted contents are written to a file with the unique id as the name in the vault's `content/` directory.
5. The file index is updated with the file's metadata.

Exporting a file performs the reverse process: the application retrieves its encrypted contents, decrypts them, and writes the original data to the selected destination.

### Zipping
On the vault selection screen, next to the `Open` button you can see the one that says `Zip`. If you click it and choose a location, the directory backing the vault will be scanned, and you will receive a .zip file with **all** its contents at the selected destination. 

In order to unzip a vault, run a program that can un-archive a .zip file, then move the resulting directory into the `Vault directory` (the one you see in the top text field of the vault selection screen)

This option is useful if, say, you want to backup the data and copy it to another device, which we suggest you do. If .pubdata or .privdata get damaged, you might not be able to ever decrypt the file.

If you have more than one computer and you use datasayf, it's probably worth installing the program on both and backup the important data, so you don't lose it if something happens to one of them.

### Trash
Every vault has a special subdirectory `./trash`. When you delete a file, instead of being deleted right away, it's moved there, so you don't accidentally delete important data. Once a file is there, it can either be restored or actually deleted. Trash is not cleared automatically, and is exported when a vault is being zipped.

## Design principles

Datasayf follows several basic principles:

- **Isolation:** Every vault has independent metadata and encryption keys.
- **Separation of concerns:** Public metadata, private metadata, file indexing, and file contents are stored separately.
- **Minimal dependencies:** The storage format does not require a database or external server.

## Technology

- Python
- PySide6 / Qt 6
- AES-256-GCM for authenticated encryption
- Argon2 password-based key derivation

## Status

A minimal version is complete, but it may contain bugs or vulnerabilities. Use at your own risk.

## License

GNU General Public License v3.0 (GPL-3.0).

## AI Use

Some parts of the code (and this README) were partially written by AI and checked by me.