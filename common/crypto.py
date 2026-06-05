"""
Cryptographic utilities for secure payload transmission
AES encryption/decryption for data exfiltration

EDUCATIONAL USE ONLY
"""
import base64
import hashlib
import os
from pathlib import Path
import sys
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives import padding
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("[!] Warning: cryptography library not installed")
    print("[!] Install with: pip install cryptography")


class AESCrypto:
    """AES encryption/decryption for payloads"""

    def __init__(self, key: bytes = None):
        """
        Initialize with encryption key
        If no key provided, generates a random one
        """
        if not CRYPTO_AVAILABLE:
            raise ImportError("cryptography library required for AES encryption")

        if key is None:
            # Generate random 256-bit key
            self.key = os.urandom(32)
        elif isinstance(key, str):
            # Derive key from password using SHA-256
            self.key = hashlib.sha256(key.encode()).digest()
        else:
            self.key = key

    def encrypt(self, data: bytes) -> tuple[bytes, bytes]:
        """
        Encrypt data with AES-256-CBC
        Returns: (encrypted_data, iv)
        """
        # Generate random IV
        iv = os.urandom(16)

        # Create cipher
        cipher = Cipher(
            algorithms.AES(self.key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()

        # Pad data to block size
        padder = padding.PKCS7(algorithms.AES.block_size).padder()
        padded_data = padder.update(data) + padder.finalize()

        # Encrypt
        encrypted = encryptor.update(padded_data) + encryptor.finalize()

        return encrypted, iv

    def decrypt(self, encrypted_data: bytes, iv: bytes) -> bytes:
        """
        Decrypt AES-256-CBC encrypted data
        """
        # Create cipher
        cipher = Cipher(
            algorithms.AES(self.key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()

        # Decrypt
        padded_data = decryptor.update(encrypted_data) + decryptor.finalize()

        # Unpad
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        data = unpadder.update(padded_data) + unpadder.finalize()

        return data

    def encrypt_file(self, file_path: str) -> tuple[bytes, bytes]:
        """
        Encrypt file contents
        Returns: (encrypted_data, iv)
        """
        with open(file_path, 'rb') as f:
            data = f.read()

        return self.encrypt(data)

    def decrypt_to_file(self, encrypted_data: bytes, iv: bytes, output_path: str):
        """Decrypt and save to file"""
        data = self.decrypt(encrypted_data, iv)

        with open(output_path, 'wb') as f:
            f.write(data)

    def get_key_b64(self) -> str:
        """Get Base64-encoded key for transmission"""
        return base64.b64encode(self.key).decode()

    @classmethod
    def from_b64_key(cls, b64_key: str):
        """Create AESCrypto instance from Base64-encoded key"""
        key = base64.b64decode(b64_key.encode())
        return cls(key=key)


class SecurePayload:
    """
    Wrapper for encrypted payload transmission via Google Sheets
    Format: IV (16 bytes) + Encrypted Data
    """

    def __init__(self, aes_crypto: AESCrypto):
        self.crypto = aes_crypto

    def prepare_payload(self, data: bytes) -> str:
        """
        Encrypt data and prepare for transmission
        Returns: Base64-encoded (IV + encrypted_data)
        """
        encrypted, iv = self.crypto.encrypt(data)

        # Combine IV and encrypted data
        payload = iv + encrypted

        # Encode to Base64 for text-safe transmission
        return base64.b64encode(payload).decode()

    def extract_payload(self, b64_payload: str) -> bytes:
        """
        Extract and decrypt payload
        """
        # Decode from Base64
        payload = base64.b64decode(b64_payload.encode())

        # Extract IV (first 16 bytes)
        iv = payload[:16]
        encrypted_data = payload[16:]

        # Decrypt
        return self.crypto.decrypt(encrypted_data, iv)

    def encrypt_chunk(self, chunk: str) -> str:
        """
        Encrypt a text chunk (for Google Sheets)
        Input: Plain text chunk
        Output: Encrypted Base64 string
        """
        return self.prepare_payload(chunk.encode())

    def decrypt_chunk(self, encrypted_chunk: str) -> str:
        """
        Decrypt a chunk
        Input: Encrypted Base64 string
        Output: Plain text
        """
        return self.extract_payload(encrypted_chunk).decode()


class KeyManager:
    """Manages encryption keys for C2 framework"""

    def __init__(self, key_file: str = None):
        """
        Initialize key manager
        If key_file exists, loads key from file
        Otherwise generates new key
        """
        self.key_file = key_file or ".aptsheet_key"
        self.crypto = None

        if os.path.exists(self.key_file):
            self.load_key()
        else:
            self.generate_key()

    def generate_key(self):
        """Generate new random key"""
        self.crypto = AESCrypto()
        print(f"[+] Generated new encryption key")

    def save_key(self):
        """Save key to file (DANGEROUS - for demo only)"""
        if self.crypto:
            with open(self.key_file, 'w') as f:
                f.write(self.crypto.get_key_b64())
            print(f"[+] Key saved to {self.key_file}")

    def load_key(self):
        """Load key from file"""
        try:
            with open(self.key_file, 'r') as f:
                b64_key = f.read().strip()
            self.crypto = AESCrypto.from_b64_key(b64_key)
            print(f"[+] Loaded encryption key from {self.key_file}")
        except Exception as e:
            print(f"[!] Failed to load key: {e}")
            self.generate_key()

    def get_crypto(self) -> AESCrypto:
        """Get AESCrypto instance"""
        return self.crypto


# Utility functions for easy integration
def encrypt_file_for_exfil(file_path: str, password: str = None) -> tuple[str, str]:
    """
    Convenience function to encrypt file for exfiltration
    Returns: (encrypted_b64_payload, key_b64)
    """
    if not CRYPTO_AVAILABLE:
        raise ImportError("cryptography library required")

    crypto = AESCrypto(key=password.encode() if password else None)
    encrypted, iv = crypto.encrypt_file(file_path)

    # Combine IV + encrypted data
    payload = iv + encrypted
    payload_b64 = base64.b64encode(payload).decode()

    return payload_b64, crypto.get_key_b64()


def decrypt_payload(encrypted_b64: str, key_b64: str, output_path: str):
    """
    Convenience function to decrypt exfiltrated payload
    """
    if not CRYPTO_AVAILABLE:
        raise ImportError("cryptography library required")

    # Decode payload
    payload = base64.b64decode(encrypted_b64.encode())

    # Extract IV
    iv = payload[:16]
    encrypted_data = payload[16:]

    # Decrypt
    crypto = AESCrypto.from_b64_key(key_b64)
    data = crypto.decrypt(encrypted_data, iv)

    # Save
    with open(output_path, 'wb') as f:
        f.write(data)


# Example usage
if __name__ == '__main__':
    if not CRYPTO_AVAILABLE:
        print("[!] Install cryptography: pip install cryptography")
        sys.exit(1)

    print("=== AES Encryption Demo ===\n")

    # Create crypto instance
    crypto = AESCrypto(key="my_secret_password")
    print(f"Key (B64): {crypto.get_key_b64()}\n")

    # Encrypt some data
    data = b"This is secret data from the agent"
    encrypted, iv = crypto.encrypt(data)

    print(f"Original: {data}")
    print(f"Encrypted: {base64.b64encode(encrypted).decode()}")
    print(f"IV: {base64.b64encode(iv).decode()}\n")

    # Decrypt
    decrypted = crypto.decrypt(encrypted, iv)
    print(f"Decrypted: {decrypted}")

    print("\n=== Secure Payload Demo ===\n")

    # Secure payload wrapper
    secure = SecurePayload(crypto)

    # Prepare payload for transmission
    payload = secure.prepare_payload(data)
    print(f"Payload for transmission: {payload[:50]}...")

    # Extract payload
    extracted = secure.extract_payload(payload)
    print(f"Extracted data: {extracted}")

    print("\n=== Key Manager Demo ===\n")

    # Key manager
    km = KeyManager(".demo_key")
    km.save_key()

    # Use the crypto
    test_crypto = km.get_crypto()
    test_encrypted, test_iv = test_crypto.encrypt(b"Test with key manager")
    print(f"Encrypted with key manager: {base64.b64encode(test_encrypted).decode()[:50]}...")

    # Clean up
    if os.path.exists(".demo_key"):
        os.remove(".demo_key")
        print("\n[+] Cleaned up demo key file")
