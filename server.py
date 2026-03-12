from flask import Flask, request, jsonify, send_file
import os
import hmac
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

app = Flask(__name__)

STORAGE = "storage"
KEY_FILE = "key.key"

os.makedirs(STORAGE, exist_ok=True)

# Load or create key
def load_key():
    if not os.path.exists(KEY_FILE):
        key = AESGCM.generate_key(bit_length=128)
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key

key = load_key()

# Upload endpoint
@app.route("/upload", methods=["POST"])
def upload():

    filename = request.form["filename"]
    data = request.files["chunk"].read()
    client_hmac = request.form["hmac"].encode()

    server_hmac = hmac.new(key, data, hashlib.sha256).hexdigest().encode()

    if not hmac.compare_digest(client_hmac, server_hmac):
        return jsonify({"error":"Integrity check failed"}),400

    path = os.path.join(STORAGE, filename + ".enc")

    with open(path, "ab") as f:
        f.write(data)

    return jsonify({"status":"chunk stored"})


# Download endpoint
@app.route("/download/<filename>")
def download(filename):

    path = os.path.join(STORAGE, filename + ".enc")

    if not os.path.exists(path):
        return jsonify({"error":"file not found"}),404

    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    app.run(port=5000)