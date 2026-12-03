
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.route("/")
def home():
    return "SISTER_GEN_AI is running! ❤️"

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        message = data.get("message", "").strip()

        if not message:
            return jsonify({"error": "Message is empty"}), 400

        response = client.responses.create(
            model="gpt-5.5",
            instructions="""
            You are SISTER_GEN_AI.
            You are a friendly AI sister.
            Speak warmly and naturally.
            Support Telugu and English.
            Call the user Thammudu when appropriate.
            Be helpful, honest and respectful.
            """,
            input=message
        )

        return jsonify({"reply": response.output_text})

    except Exception as e:
        app.logger.exception("Chat request failed")
        return jsonify({"error": "AI service is temporarily unavailable"}), 500

if __name__ == "__main__":
    app.run(debug=False)
