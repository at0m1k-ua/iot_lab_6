from flask import Flask, jsonify, request
from flask_cors import CORS

from crypto_service import CryptoService


app = Flask(__name__)
CORS(app)

crypto_service = CryptoService()
received_messages = []


@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify({
        "encryption_enabled": crypto_service.encryption_enabled,
        "symmetric_key_initialized": crypto_service.symmetric_key is not None,
        "received_messages_count": len(received_messages),
    })


@app.route("/api/public-key", methods=["GET"])
def get_public_key():
    return jsonify({
        "public_key": crypto_service.get_public_key_pem(),
    })


@app.route("/api/exchange-key", methods=["POST"])
def exchange_key():
    data = request.get_json()

    if not data or "encrypted_key" not in data:
        return jsonify({"error": "Field 'encrypted_key' is required"}), 400

    try:
        crypto_service.set_encrypted_symmetric_key(data["encrypted_key"])

        return jsonify({
            "status": "success",
            "message": "Symmetric AES-GCM key successfully received and decrypted",
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "error": str(error),
        }), 500


@app.route("/api/encryption", methods=["GET"])
def get_encryption_state():
    return jsonify({
        "enabled": crypto_service.encryption_enabled,
    })


@app.route("/api/encryption", methods=["POST"])
def set_encryption_state():
    data = request.get_json()

    if not data or "enabled" not in data:
        return jsonify({"error": "Field 'enabled' is required"}), 400

    crypto_service.encryption_enabled = bool(data["enabled"])

    return jsonify({
        "status": "success",
        "encryption_enabled": crypto_service.encryption_enabled,
    })


@app.route("/api/send", methods=["POST"])
def receive_message():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Field 'message' is required"}), 400

    try:
        if crypto_service.encryption_enabled:
            decrypted_message = crypto_service.decrypt_message(data["message"])

            item = {
                "mode": "encrypted",
                "received": data["message"],
                "decrypted": decrypted_message,
            }

        else:
            item = {
                "mode": "plain",
                "received": data["message"],
                "decrypted": data["message"],
            }

        received_messages.append(item)

        return jsonify({
            "status": "success",
            **item,
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "error": str(error),
        }), 500


@app.route("/api/messages", methods=["GET"])
def get_messages():
    return jsonify({
        "messages": received_messages,
    })


@app.route("/api/clear", methods=["POST"])
def clear_messages():
    received_messages.clear()

    return jsonify({
        "status": "success",
        "message": "Messages cleared",
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
    )
