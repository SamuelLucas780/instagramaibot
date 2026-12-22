
import os
import secrets
import hashlib
import pyotp

from flask import Flask, request, jsonify, session

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")
TOTP_SECRET = os.environ.get("TOTP_SECRET", "")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route("/")
def home():
    return jsonify({"status": "Instagram AI Bot backend online"})

@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}

    email = data.get("email", "")
    password = data.get("password", "")

    if email != ADMIN_EMAIL or hash_password(password) != ADMIN_PASSWORD_HASH:
        return jsonify({"error": "Credenciais inválidas"}), 401

    session["pending_2fa"] = True
    return jsonify({"message": "Senha correta. Informe o código 2FA."})

@app.route("/verify-2fa", methods=["POST"])
def verify_2fa():
    if not session.get("pending_2fa"):
        return jsonify({"error": "Faça login primeiro"}), 401

    data = request.json or {}
    code = data.get("code", "")

    totp = pyotp.TOTP(TOTP_SECRET)

    if not totp.verify(code, valid_window=1):
        return jsonify({"error": "Código incorreto"}), 401

    session.pop("pending_2fa", None)
    session["authenticated"] = True

    return jsonify({"message": "Autenticação concluída"})

@app.route("/admin")
def admin():
    if not session.get("authenticated"):
        return jsonify({"error": "Não autorizado"}), 401

    return jsonify({"message": "Painel administrativo protegido"})

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logout realizado"})

if __name__ == "__main__":
    app.run()
