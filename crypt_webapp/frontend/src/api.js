const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

export async function getPublicKey() {
  const res = await fetch(`${API_URL}/api/public-key`);
  return res.json();
}

export async function exchangeKey(encryptedKey) {
  const res = await fetch(`${API_URL}/api/exchange-key`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ encrypted_key: encryptedKey })
  });
  return res.json();
}

export async function setEncryption(enabled) {
  const res = await fetch(`${API_URL}/api/encryption`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ enabled })
  });
  return res.json();
}

export async function sendMessage(message) {
  const res = await fetch(`${API_URL}/api/send`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  return res.json();
}

export async function getMessages() {
  const res = await fetch(`${API_URL}/api/messages`);
  return res.json();
}

export async function clearMessages() {
  const res = await fetch(`${API_URL}/api/clear`, {
    method: "POST"
  });
  return res.json();
}
