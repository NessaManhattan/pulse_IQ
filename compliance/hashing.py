import hashlib

def sha256_bytes(file_bytes: bytes) -> str:
    """Return the SHA-256 fingerprint of an uploaded file's bytes."""
    return hashlib.sha256(file_bytes).hexdigest()
