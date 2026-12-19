import os
import json

from argon2.low_level import Type, hash_secret_raw
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536  # 64MB
ARGON2_PARALLELISM = 4

SALT_SIZE = 16
KEY_SIZE = 32
NONCE_SIZE = 12


# random secure salt
def generate_salt() -> bytes:
    return os.urandom(SALT_SIZE)

# random master key for vault
def generate_master_key() -> bytes:
    return os.urandom(KEY_SIZE)

# derives a 256-bit encryption key from a string password, using argon2id
def derive_key(password: str, salt: bytes) -> bytes:

    if not isinstance(password, str):
        raise TypeError("Password must be a string")

    if len(password) == 0:
        raise ValueError("Password cannot be empty")

    if len(salt) != SALT_SIZE:
        raise ValueError("Salt must be exactly 16 bytes")

    return hash_secret_raw(
        secret=password.encode("utf-8"),
        salt=salt,
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST,
        parallelism=ARGON2_PARALLELISM,
        hash_len=KEY_SIZE,
        type=Type.ID,
    )


# encrypts data using AES-256-GCM
# returns 12-byte nonce + ciphertext
def encrypt_data(
    key: bytes,
    plaintext: bytes,
) -> bytes:
    if len(key) != KEY_SIZE:
        raise ValueError("Encryption key must be exactly 32 bytes")

    if not isinstance(plaintext, bytes):
        raise TypeError("Plaintext must be bytes")

    nonce = os.urandom(NONCE_SIZE)

    aes = AESGCM(key)
    ciphertext = aes.encrypt(nonce, plaintext, None)

    return nonce + ciphertext


# decrypts data encrypted with encrypt_data
def decrypt_data(
    key: bytes,
    encrypted_data: bytes,
) -> bytes:

    if len(key) != KEY_SIZE:
        raise ValueError("Decryption key must be exactly 32 bytes")

    if not isinstance(encrypted_data, bytes):
        raise TypeError("Encrypted data must be bytes")

    if len(encrypted_data) < NONCE_SIZE + 16:
        raise ValueError("Encrypted data is too short")

    nonce = encrypted_data[:NONCE_SIZE]
    ciphertext = encrypted_data[NONCE_SIZE:]

    aes = AESGCM(key)

    return aes.decrypt(nonce, ciphertext, None)



def wrap_privdata(
    data: dict[str, str],
    salt: bytes,
    password: str,
) -> bytes:
    derived_key = derive_key(password, salt)

    plaintext = json.dumps(data).encode("UTF-8")

    return encrypt_data(derived_key, plaintext)


def unwrap_privdata(
    wrapped: bytes,
    salt: bytes,
    password: str,
) -> dict[str, str]:
    derived_key = derive_key(password, salt)

    plaintext = decrypt_data(derived_key, wrapped)

    data = json.loads(plaintext.decode("UTF-8"))

    if not isinstance(data, dict):
        raise ValueError("Invalid private data")

    return data
