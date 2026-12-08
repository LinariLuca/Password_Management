"""
Encrypted password vault (logic only: no input() and no print()).

The encryption key is NOT stored anywhere. It is derived from the master password
with scrypt and a random salt, so the vault file is useless without that password.
Everything (service, account, password) is encrypted together with Fernet, which
also detects a wrong password or a tampered file.
"""

import base64
import json
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MIN_MASTER_LENGTH = 12
SCRYPT_PARAMS = dict(length=32, n=2**15, r=8, p=1)  # n=2**14 is the documented minimum for interactive logins


class VaultError(Exception):
    """Base class for vault problems."""


class WrongPassword(VaultError):
    """The master password is wrong (or the file was modified)."""


class CorruptedVault(VaultError):
    """The vault file is not in the expected format."""


class Vault:
    def __init__(self, path="vault.json"):
        self.path = path
        self.entries = []  # list of {"service": ..., "account": ..., "password": ...}
        self._salt = None
        self._fernet = None

    def exists(self):
        return os.path.exists(self.path)

    @staticmethod
    def _make_fernet(master_password, salt):
        key = Scrypt(salt=salt, **SCRYPT_PARAMS).derive(master_password.encode())
        return Fernet(base64.urlsafe_b64encode(key))

    def create(self, master_password):
        """Create a new, empty vault protected by the given master password."""
        if self.exists():
            raise FileExistsError(f"{self.path} already exists")
        if len(master_password) < MIN_MASTER_LENGTH:
            raise ValueError(f"The master password must have at least {MIN_MASTER_LENGTH} characters")
        self._salt = os.urandom(16)
        self._fernet = self._make_fernet(master_password, self._salt)
        self.entries = []
        self._save()

    def unlock(self, master_password):
        """Open an existing vault. Raises WrongPassword if the password is wrong."""
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            salt = base64.b64decode(data["salt"])
            token = data["data"].encode()
        except (OSError, ValueError, KeyError, AttributeError) as error:
            raise CorruptedVault(f"{self.path} is not a valid vault file") from error
        fernet = self._make_fernet(master_password, salt)
        try:
            entries = json.loads(fernet.decrypt(token))
        except InvalidToken as error:
            raise WrongPassword("Wrong master password") from error
        except ValueError as error:
            raise CorruptedVault("The vault content is damaged") from error
        self._salt, self._fernet, self.entries = salt, fernet, entries

    def add(self, service, account, password):
        service, account = service.strip(), account.strip()
        if not service or not password:
            raise ValueError("Service and password cannot be empty")
        self.entries.append({"service": service, "account": account, "password": password})
        self._save()

    def delete(self, index):
        """Remove the entry at the given position (0 is the first). Raises IndexError if it does not exist."""
        removed = self.entries.pop(index)
        self._save()
        return removed

    def _save(self):
        content = {
            "version": 1,
            "salt": base64.b64encode(self._salt).decode(),
            "data": self._fernet.encrypt(json.dumps(self.entries).encode()).decode(),
        }
        temporary = self.path + ".tmp"  # write a copy first: a crash never leaves a half-written vault
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # only the current user can read it, from the first byte
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(content, f)
        os.replace(temporary, self.path)
