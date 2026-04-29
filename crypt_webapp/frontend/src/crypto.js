import forge from "node-forge";

export function generateAesKeyBase64() {
  const key = window.crypto.getRandomValues(new Uint8Array(32));
  return bytesToBase64(key);
}

export function encryptSymmetricKeyWithRSA(aesKeyBase64, publicKeyPem) {
  const publicKey = forge.pki.publicKeyFromPem(publicKeyPem);

  const encrypted = publicKey.encrypt(aesKeyBase64, "RSA-OAEP", {
    md: forge.md.sha256.create(),
    mgf1: {
      md: forge.md.sha256.create()
    }
  });

  return forge.util.bytesToHex(encrypted);
}

export async function encryptMessage(message, aesKeyBase64) {
  const keyBytes = base64ToBytes(aesKeyBase64);

  const cryptoKey = await window.crypto.subtle.importKey(
    "raw",
    keyBytes,
    { name: "AES-GCM" },
    false,
    ["encrypt"]
  );

  const nonce = window.crypto.getRandomValues(new Uint8Array(12));
  const encodedMessage = new TextEncoder().encode(message);

  const encryptedBuffer = await window.crypto.subtle.encrypt(
    {
      name: "AES-GCM",
      iv: nonce
    },
    cryptoKey,
    encodedMessage
  );

  const encryptedBytes = new Uint8Array(encryptedBuffer);

  const payload = new Uint8Array(nonce.length + encryptedBytes.length);
  payload.set(nonce, 0);
  payload.set(encryptedBytes, nonce.length);

  return bytesToBase64(payload);
}

function base64ToBytes(base64) {
  const binary = atob(base64);
  return Uint8Array.from(binary, char => char.charCodeAt(0));
}

function bytesToBase64(bytes) {
  let binary = "";
  bytes.forEach(byte => {
    binary += String.fromCharCode(byte);
  });
  return btoa(binary);
}
