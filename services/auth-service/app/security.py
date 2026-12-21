"""Password hashing with Argon2id (SEC-1)."""

from argon2 import PasswordHasher

# Argon2id with the library's default settings, which follow RFC 9106 (memory, time, salt).
# A random salt is generated for each password: two identical passwords give different hashes.
# The result looks like "$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>": it stores its own settings.
_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Return the Argon2id hash of a password, to store instead of the password itself."""

    return _hasher.hash(password)
