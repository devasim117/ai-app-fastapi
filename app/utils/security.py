from argon2 import PasswordHasher

_ph = PasswordHasher()

def hash_password(plain_password: str) -> str:
    return _ph.hash(plain_password)
