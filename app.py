import os, json, requests
from flask import Flask, request, jsonify

app = Flask(__name__)
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "change-this-token")
ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
IG_USER_ID = os.getenv("INSTAGRAM_USER_ID", "")
GRAPH_VERSION = os.getenv("GRAPH_API_VERSION", "v23.0")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
AUTO_REPLY_DM = os.getenv("AUTO_REPLY_DM", "true").lower() == "true"
AUTO_REPLY_COMMENTS = os.getenv("AUTO_REPLY_COMMENTS", "false").lower() == "true"

def graph_post(endpoint, payload):
    if not ACCESS_TOKEN:
        raise RuntimeError("Missing INSTAGRAM_ACCESS_TOKEN")
    payload["access_token"] = ACCESS_TOKEN
    response = requests.post(
        f"https://graph.facebook.com/{GRAPH_VERSION}/{endpoint}",
        data=payload, timeout=20
    )
    print("Meta API:", response.status_code, response.text[:400])
    response.raise_for_status()
    return response.json()

def ai_reply(message):
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            result = client.responses.create(
                model=os.getenv("OPENAI_MODEL", "gpt-5"),
                instructions=os.getenv("BOT_INSTRUCTIONS",
                    "Responda em português, com simpatia e brevidade. Não invente informações."),
                input=message
            )
            return result.output_text
        except Exception as exc:
            print("AI error:", exc)
    msg = message.lower()
    if any(x in msg for x in ["oi", "olá", "ola", "bom dia", "boa tarde", "boa noite"]):
        return "Olá! 😊 Obrigado por chamar. Como posso ajudar?"
    if any(x in msg for x in ["preço", "preco", "valor", "quanto custa"]):
        return "Obrigado pelo interesse! Vou encaminhar sua pergunta para confirmarem o valor."
    return "Obrigado pela mensagem! 😊 Recebi seu contato."

def send_dm(sender_id, text):
    graph_post(f"{IG_USER_ID}/messages", {
        "recipient": json.dumps({"id": sender_id}),
        "message": json.dumps({"text": text}, ensure_ascii=False)
    })

def reply_comment(comment_id, text):
    graph_post(f"{comment_id}/replies", {"message": text})

@app.get("/")
def home():
    return jsonify({"status": "Bot server online", "dm_auto_reply": AUTO_REPLY_DM,
                    "comment_auto_reply": AUTO_REPLY_COMMENTS})

@app.get("/health")
def health():
    return "ok", 200

@app.get("/webhook")
def verify():
    if request.args.get("hub.mode") == "subscribe" and request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge", ""), 200
    return "Verification failed", 403

@app.post("/webhook")
def webhook():
    data = request.get_json(silent=True) or {}
    print("Webhook event:", data)
    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender = event.get("sender", {}).get("id")
            message = event.get("message", {})
            text = message.get("text")
            if sender and text and not message.get("is_echo") and AUTO_REPLY_DM:
                try:
                    send_dm(sender, ai_reply(text))
                except Exception as exc:
                    print("DM send failed:", exc)
        for change in entry.get("changes", []):
            value = change.get("value", {})
            comment_id = value.get("id") or value.get("comment_id")
            text = value.get("text")
            if comment_id and text and AUTO_REPLY_COMMENTS:
                try:
                    reply_comment(comment_id, ai_reply(text))
                except Exception as exc:
                    print("Comment reply failed:", exc)
    return "EVENT_RECEIVED", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
