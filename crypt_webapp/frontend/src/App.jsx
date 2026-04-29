import { useState } from "react";
import {
  clearMessages,
  exchangeKey,
  getMessages,
  getPublicKey,
  sendMessage,
  setEncryption
} from "./api";
import {
  encryptMessage,
  encryptSymmetricKeyWithRSA,
  generateAesKeyBase64
} from "./crypto";

export default function App() {
  const [publicKey, setPublicKey] = useState("");
  const [symmetricKey, setSymmetricKey] = useState("");
  const [encryptionEnabled, setEncryptionEnabled] = useState(true);
  const [message, setMessage] = useState("Дані лічильника: temperature=72.5; power=1250W");
  const [response, setResponse] = useState(null);
  const [messages, setMessages] = useState([]);

  async function initializeSession() {
    const publicKeyResponse = await getPublicKey();
    const generatedKey = generateAesKeyBase64();
    const encryptedKey = encryptSymmetricKeyWithRSA(
      generatedKey,
      publicKeyResponse.public_key
    );

    await exchangeKey(encryptedKey);

    setPublicKey(publicKeyResponse.public_key);
    setSymmetricKey(generatedKey);
  }

  async function toggleEncryption() {
    const nextValue = !encryptionEnabled;
    await setEncryption(nextValue);
    setEncryptionEnabled(nextValue);
  }

  async function submitMessage() {
    let payload = message;

    if (encryptionEnabled) {
      payload = await encryptMessage(message, symmetricKey);
    }

    const result = await sendMessage(payload);
    setResponse(result);

    const list = await getMessages();
    setMessages(list.messages);
  }

  async function clearAll() {
    await clearMessages();
    setMessages([]);
    setResponse(null);
  }

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", fontFamily: "Arial" }}>
      <h1>IoT TLS-like Encryption Demo</h1>

      <button onClick={initializeSession}>
        Ініціалізувати TLS-сесію
      </button>

      <button onClick={toggleEncryption} style={{ marginLeft: 12 }}>
        Шифрування: {encryptionEnabled ? "увімкнено" : "вимкнено"}
      </button>

      <button onClick={clearAll} style={{ marginLeft: 12 }}>
        Очистити
      </button>

      <h3>Симетричний ключ</h3>
      <textarea value={symmetricKey} readOnly rows={2} style={{ width: "100%" }} />

      <h3>Повідомлення IoT-пристрою</h3>
      <textarea
        value={message}
        onChange={e => setMessage(e.target.value)}
        rows={4}
        style={{ width: "100%" }}
      />

      <br />
      <br />

      <button onClick={submitMessage}>
        Надіслати повідомлення
      </button>

      <h3>Відповідь сервера</h3>
      <pre>{response ? JSON.stringify(response, null, 2) : "Немає відповіді"}</pre>

      <h3>Отримані повідомлення</h3>
      <pre>{JSON.stringify(messages, null, 2)}</pre>

      <h3>Public Key сервера</h3>
      <textarea value={publicKey} readOnly rows={8} style={{ width: "100%" }} />
    </div>
  );
}
