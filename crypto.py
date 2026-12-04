import hashlib
import hmac
import secrets


def stream_xor(data: bytes, key: bytes, nonce: bytes) -> bytes:
    """XOR setiap byte dengan aliran kunci HMAC-SHA256 berbasis counter."""
    stream = bytearray()
    for counter in range((len(data) + 31) // 32):
        stream.extend(hmac.new(key, nonce + counter.to_bytes(8, 'big'), hashlib.sha256).digest())
    return bytes(a ^ b for a, b in zip(data, stream))


def encrypt(text, key):
    nonce = secrets.token_bytes(16)
    return nonce, stream_xor(text.encode('utf-8'), key, nonce)


def decrypt(nonce, ciphertext, key):
    return stream_xor(bytes(ciphertext), key, bytes(nonce)).decode('utf-8')
