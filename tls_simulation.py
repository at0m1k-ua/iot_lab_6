from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes


def generate_rsa_key_pair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()
    return private_key, public_key


def generate_symmetric_key() -> bytes:
    return Fernet.generate_key()


def encrypt_symmetric_key(symmetric_key: bytes, public_key) -> bytes:
    return public_key.encrypt(
        symmetric_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def decrypt_symmetric_key(encrypted_key: bytes, private_key) -> bytes:
    return private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def encrypt_message(message: str, symmetric_key: bytes) -> bytes:
    cipher = Fernet(symmetric_key)
    return cipher.encrypt(message.encode("utf-8"))


def decrypt_message(encrypted_message: bytes, symmetric_key: bytes) -> str:
    cipher = Fernet(symmetric_key)
    return cipher.decrypt(encrypted_message).decode("utf-8")


def main():
    print("=== TLS-подібна симуляція захищеного обміну ===\n")

    print("1. Сервер генерує RSA-пару ключів")
    server_private_key, server_public_key = generate_rsa_key_pair()

    print("2. Клієнт генерує симетричний ключ AES/Fernet")
    client_symmetric_key = generate_symmetric_key()

    print("3. Клієнт шифрує симетричний ключ відкритим ключем сервера")
    encrypted_symmetric_key = encrypt_symmetric_key(
        client_symmetric_key,
        server_public_key,
    )

    print("4. Сервер розшифровує симетричний ключ своїм закритим ключем")
    server_symmetric_key = decrypt_symmetric_key(
        encrypted_symmetric_key,
        server_private_key,
    )

    print("5. Перевірка: ключі клієнта і сервера однакові")
    print(client_symmetric_key == server_symmetric_key)

    message = "Дані лічильника: temperature=72.5; power=1250W; voltage=220V"

    print("\n6. Клієнт шифрує повідомлення симетричним ключем")
    encrypted_message = encrypt_message(message, client_symmetric_key)

    print("7. Сервер розшифровує повідомлення тим самим симетричним ключем")
    decrypted_message = decrypt_message(encrypted_message, server_symmetric_key)

    print("\nПочаткове повідомлення:")
    print(message)

    print("\nЗашифрований симетричний ключ:")
    print(encrypted_symmetric_key.hex())

    print("\nЗашифроване повідомлення:")
    print(encrypted_message.decode("utf-8"))

    print("\nРозшифроване повідомлення:")
    print(decrypted_message)


if __name__ == "__main__":
    main()
