# Datasayf

**Datasayf** is a desktop application for securely storing files and sensitive information in encrypted vaults.

Each vault is an independent directory containing encrypted data and metadata. Access to a vault is protected by a password, which is used to derive the key needed to access its encrypted metadata.

## Getting Started

### Requirements

- Python 3.10 or newer.
- pip.
- Git.
- Linux. (might not work as expected on other operating systems)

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
```

### Vault metadata

Each metadata file serves a different purpose:

| File | Description |
|---|---|
| `.pubinfo` | Public, unencrypted vault information, including the password derivation salt and vault owner. |
| `.privinfo` | Encrypted private vault metadata, including the master encryption key and timestamps. |
| `.findex` | Encrypted index containing information about stored files. |
| `content/` | Contains the encrypted files. |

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