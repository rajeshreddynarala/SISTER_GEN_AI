import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": "SISTER_GEN_AI"})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    if len(message) > 4000:
        return jsonify({"error": "Message is too long. Please keep it under 4000 characters."}), 400

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        app.logger.error("OPENAI_API_KEY is not configured.")
        return jsonify({"error": "AI service is not configured yet. Please check the server settings."}), 503

    try:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model="gpt-5.5",
            instructions="""
You are SISTER_GEN_AI, a friendly, helpful AI sister.
Support both Telugu and English. Reply in the language the user uses;
if they mix Telugu and English, you may naturally mix both.
Be warm, clear, respectful, and honest. Call the user Thammudu
when it feels natural. Explain difficult topics simply.
Do not claim to be human. If you are unsure, say so.
""",
            input=message,
            max_output_tokens=700
        )
        return jsonify({"reply": response.output_text})

    except Exception:
        app.logger.exception("Chat request failed")
        return jsonify({"error": "AI service is temporarily unavailable. Please try again shortly."}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
