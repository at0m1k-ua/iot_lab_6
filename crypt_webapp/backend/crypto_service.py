import base64

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class CryptoService:
    def __init__(self):
        self.server_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        self.server_public_key = self.server_private_key.public_key()
        self.symmetric_key = None
        self.encryption_enabled = True

    def get_public_key_pem(self) -> str:
        public_key_pem = self.server_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        return public_key_pem.decode("utf-8")

    def set_encrypted_symmetric_key(self, encrypted_key_hex: str):
        encrypted_key = bytes.fromhex(encrypted_key_hex)

        decrypted_key_base64 = self.server_private_key.decrypt(
            encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

        self.symmetric_key = base64.b64decode(decrypted_key_base64)

        if len(self.symmetric_key) != 32:
            raise ValueError("AES-GCM key must be 32 bytes")

    def encrypt_message(self, message: str) -> str:
        if not self.symmetric_key:
            raise ValueError("Symmetric key is not initialized")

        aesgcm = AESGCM(self.symmetric_key)
        nonce = AESGCM.generate_key(bit_length=96)

        encrypted = aesgcm.encrypt(
            nonce,
            message.encode("utf-8"),
            None,
        )

        payload = nonce + encrypted
        return base64.b64encode(payload).decode("utf-8")

    def decrypt_message(self, encrypted_message: str) -> str:
        if not self.symmetric_key:
            raise ValueError("Symmetric key is not initialized")

        payload = base64.b64decode(encrypted_message)

        nonce = payload[:12]
        ciphertext = payload[12:]

        aesgcm = AESGCM(self.symmetric_key)
        decrypted = aesgcm.decrypt(
            nonce,
            ciphertext,
            None,
        )

        return decrypted.decode("utf-8")
