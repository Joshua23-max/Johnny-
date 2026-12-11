import os
import json
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Disable Gemini safety blocking
SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

model = genai.GenerativeModel(
    model_name=GEMINI_MODEL,
    safety_settings=SAFETY_SETTINGS,
)

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY

@app.route("/")
def index():
    # Serve chat interface
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    # Parse request JSON
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not message:
        return jsonify({"error": "empty message"}), 400

    if not isinstance(history, list):
        return jsonify({"error": "history must be a list"}), 400

    # Build Gemini contents array from history + new message
    contents = []
    for item in history:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        text = item.get("text")
        if role in ("user", "model") and isinstance(text, str) and text.strip():
            contents.append({
                "role": role,
                "parts": [{"text": text.strip()}]
            })

    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    try:
        response = model.generate_content(contents)
        output = getattr(response, "text", None)
        if not output:
            return jsonify({"error": "Gemini returned no text"}), 502
        return jsonify({
            "reply": output,
            "history": history + [
                {"role": "user", "text": message},
                {"role": "model", "text": output}
            ]
        })
    except Exception as exc:
        return jsonify({
            "error": f"{type(exc).__name__}: {exc}"
        }), 500

@app.route("/api/health")
def health():
    # Health check endpoint
    return jsonify({"status": "ok", "model": GEMINI_MODEL})

if __name__ == "__main__":
    # Local development server
    app.run(host="0.0.0.0", port=5000, debug=True)
