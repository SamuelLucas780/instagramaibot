
import os
import secrets
import hashlib
import time

from flask import Flask, request, jsonify, session
from flask_cors import CORS
import requests

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

CORS(app, supports_credentials=True)

EMAIL = os.environ.get("ADMIN_EMAIL")
PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")
RESEND_API_KEY = os.environ.get("RESEND_API_KEY")
EMAIL_FROM = os.environ.get("EMAIL_FROM")

otp_store = {}

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}

    email = data.get("email", "")
    password = data.get("password", "")

    if email != EMAIL or hash_password(password) != PASSWORD_HASH:
        return jsonify({"error": "Login inválido"}), 401

    code = str(secrets.randbelow(900000) + 100000)

    otp_store[email] = {
        "code": code,
        "expires": time.time() + 300
    }

    response = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "from": EMAIL_FROM,
            "to": [email],
            "subject": "Código de acesso - Instagram AI Bot",
            "text": f"Seu código de acesso é: {code}\nEle expira em 5 minutos."
        },
        timeout=15
    )

    if response.status_code not in (200, 201):
        return jsonify({"error": "Falha ao enviar código"}), 500

    return jsonify({"message": "Código enviado para seu e-mail"})

@app.route("/verify", methods=["POST"])
def verify():
    data = request.json or {}

    email = data.get("email", "")
    code = data.get("code", "")

    saved = otp_store.get(email)

    if not saved:
        return jsonify({"error": "Solicite um novo código"}), 401

    if time.time() > saved["expires"]:
        otp_store.pop(email, None)
        return jsonify({"error": "Código expirado"}), 401

    if not secrets.compare_digest(saved["code"], code):
        return jsonify({"error": "Código incorreto"}), 401

    otp_store.pop(email, None)
    session["authenticated"] = True

    return jsonify({"message": "Login autorizado"})

@app.route("/admin")
def admin():
    if not session.get("authenticated"):
        return jsonify({"error": "Não autorizado"}), 401

    return jsonify({"message": "Painel autenticado"})

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Sessão encerrada"})

if __name__ == "__main__":
    app.run()
