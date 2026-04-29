from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization


def generate_key_pair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()
    return private_key, public_key


def encrypt_text(text: str, public_key) -> bytes:
    encrypted_text = public_key.encrypt(
        text.encode("utf-8"),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return encrypted_text


def decrypt_text(encrypted_text: bytes, private_key) -> str:
    decrypted_text = private_key.decrypt(
        encrypted_text,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return decrypted_text.decode("utf-8")


def key_to_pem(key) -> str:
    if hasattr(key, "private_bytes"):
        pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    else:
        pem = key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

    return pem.decode("utf-8")


def main():
    original_text = "Дані лічильника: temperature=72.5; power=1250W; voltage=220V"

    private_key, public_key = generate_key_pair()

    encrypted_text = encrypt_text(original_text, public_key)
    decrypted_text = decrypt_text(encrypted_text, private_key)

    print("Відкритий ключ:")
    print(key_to_pem(public_key))

    print("Закритий ключ:")
    print(key_to_pem(private_key))

    print("Початковий текст:")
    print(original_text)

    print("\nЗашифрований текст:")
    print(encrypted_text.hex())

    print("\nРозшифрований текст:")
    print(decrypted_text)


if __name__ == "__main__":
    main()
