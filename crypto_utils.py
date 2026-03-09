# ==========================================
# KHAN ERP PRO - CRYPTO UTILITIES v5.0
# Created by MR AHMED
# ==========================================

import os
import base64
import getpass

try:
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


def generate_salt():
    return os.urandom(16)


def derive_key(master_password, salt):
    if not CRYPTO_AVAILABLE:
        return None
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(master_password.encode()))


def encrypt_data(data, key):
    if not CRYPTO_AVAILABLE:
        return data
    f = Fernet(key)
    return f.encrypt(data)


def decrypt_data(encrypted_data, key):
    if not CRYPTO_AVAILABLE:
        return encrypted_data
    f = Fernet(key)
    return f.decrypt(encrypted_data)


def prompt_master_key():
    return getpass.getpass("Enter Master Key: ")