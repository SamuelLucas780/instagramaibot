
from flask import Flask, request
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "Instagram AI Bot está online! 🤖"

@app.route("/webhook", methods=["GET"])
def verificar_webhook():
    token = os.environ.get("VERIFY_TOKEN", "")

    if (
        request.args.get("hub.mode") == "subscribe"
        and request.args.get("hub.verify_token") == token
    ):
        return request.args.get("hub.challenge", "")

    return "Verificação inválida", 403

@app.route("/webhook", methods=["POST"])
def receber_mensagem():
    dados = request.get_json(silent=True) or {}

    print("Evento recebido:", dados)

    return "EVENT_RECEIVED", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
z
