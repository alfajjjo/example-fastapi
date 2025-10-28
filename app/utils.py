from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password):
    return pwd_context.hash(password)

def _truncate_password(password: str) -> str:
    """Ensure password fits bcrypt's 72-byte limit safely."""
    if not isinstance(password, str):
        password = str(password)
    password_bytes = password.encode("utf-8")[:72]  # truncate to 72 bytes
    return password_bytes.decode("utf-8", errors="ignore")

def hash_password(password: str) -> str:
    """Hash password after safe truncation."""
    password = _truncate_password(password)
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password after safe truncation."""
    plain_password = _truncate_password(plain_password)
    return pwd_context.verify(plain_password, hashed_password)




