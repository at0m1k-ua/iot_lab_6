from cryptography.fernet import Fernet


def generate_key() -> bytes:
    return Fernet.generate_key()


def encrypt_text(text: str, key: bytes) -> bytes:
    cipher = Fernet(key)
    encrypted_text = cipher.encrypt(text.encode("utf-8"))
    return encrypted_text


def decrypt_text(encrypted_text: bytes, key: bytes) -> str:
    cipher = Fernet(key)
    decrypted_text = cipher.decrypt(encrypted_text)
    return decrypted_text.decode("utf-8")


def main():
    original_text = "Дані лічильника: temperature=72.5; power=1250W; voltage=220V"

    key = generate_key()

    encrypted_text = encrypt_text(original_text, key)
    decrypted_text = decrypt_text(encrypted_text, key)

    print("Симетричний ключ:")
    print(key.decode())

    print("\nПочатковий текст:")
    print(original_text)

    print("\nЗашифрований текст:")
    print(encrypted_text.decode())

    print("\nРозшифрований текст:")
    print(decrypted_text)


if __name__ == "__main__":
    main()
