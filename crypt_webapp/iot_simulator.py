import time
import requests
import base64
import os

from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


API_URL = "http://localhost:5000"


def get_public_key():
    res = requests.get(f"{API_URL}/api/public-key")
    return res.json()["public_key"]


def exchange_key(public_key_pem, aes_key):
    public_key = serialization.load_pem_public_key(
        public_key_pem.encode()
    )

    aes_key_base64 = base64.b64encode(aes_key)

    encrypted = public_key.encrypt(
        aes_key_base64,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    requests.post(
        f"{API_URL}/api/exchange-key",
        json={"encrypted_key": encrypted.hex()}
    )


def encrypt_message(message, aes_key):
    aesgcm = AESGCM(aes_key)
    nonce = os.urandom(12)

    encrypted = aesgcm.encrypt(
        nonce,
        message.encode(),
        None
    )

    payload = nonce + encrypted
    return base64.b64encode(payload).decode()


def send_data(encrypted_message):
    res = requests.post(
        f"{API_URL}/api/send",
        json={"message": encrypted_message}
    )
    return res.json()


def get_messages():
    res = requests.get(f"{API_URL}/api/messages")
    return res.json()["messages"]


def main():
    print("=== IoT Simulator started ===")

    # 1. отримати public key
    public_key = get_public_key()

    # 2. створити AES ключ
    aes_key = os.urandom(32)

    # 3. TLS handshake
    exchange_key(public_key, aes_key)

    print("TLS session established\n")

    while True:
        # генерація даних
        temp = round(60 + 20 * (os.urandom(1)[0] / 255), 2)
        power = int(1000 + 500 * (os.urandom(1)[0] / 255))

        message = f"temperature={temp}; power={power}"

        # шифрування
        encrypted = encrypt_message(message, aes_key)

        # відправка
        response = send_data(encrypted)

        print("\n--- SENT ---")
        print("raw:", message)
        print("server response:", response)

        # отримання з сервера
        messages = get_messages()

        if messages:
            last = messages[-1]

            print("\n--- RECEIVED FROM SERVER ---")
            print("mode:", last["mode"])
            print("decrypted:", last["decrypted"])

            # перевірка
            if last["decrypted"] == message:
                print("DATA VERIFIED")
            else:
                print("DATA MISMATCH")

        else:
            print("No messages on server")

        time.sleep(5)


if __name__ == "__main__":
    main()
