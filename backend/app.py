import json
import os
import urllib.error
import urllib.request

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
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

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        app.logger.error("GEMINI_API_KEY is not configured.")
        return jsonify({"error": "AI service is not configured yet. Please add GEMINI_API_KEY in Render Environment."}), 503

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are SISTER_GEN_AI, a friendly and helpful AI assistant. "
                    "Support Telugu and English. Reply in the language the user uses; "
                    "if they mix Telugu and English, you may naturally mix both. "
                    "Be warm, clear, respectful, and honest. Call the user Thammudu "
                    "when natural. Explain difficult topics simply. Do not claim to be human."
                )
            }]
        },
        "contents": [
            {"role": "user", "parts": [{"text": message}]}
        ],
        "generationConfig": {"maxOutputTokens": 700, "temperature": 0.7}
    }

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        candidates = result.get("candidates", [])
        if not candidates:
            app.logger.error("Gemini returned no candidates: %s", result)
            return jsonify({"error": "The AI did not return a reply. Please try again."}), 502

        parts = candidates[0].get("content", {}).get("parts", [])
        reply = "\\n".join(part.get("text", "") for part in parts if part.get("text"))
        if not reply.strip():
            return jsonify({"error": "The AI returned an empty reply. Please try again."}), 502

        return jsonify({"reply": reply})

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        app.logger.error("Gemini API returned HTTP %s: %s", error.code, details)
        return jsonify({"error": "Gemini API request failed. Check the API key, model access, and free-tier quota in Google AI Studio."}), 502
    except Exception:
        app.logger.exception("Chat request failed")
        return jsonify({"error": "AI service is temporarily unavailable. Please try again shortly."}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
