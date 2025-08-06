from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os
import openai
import requests

load_dotenv()

app = Flask(__name__)

openai.api_key = os.getenv("OPENAI_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")


@app.route("/status", methods=["GET"])
def status():
    return jsonify({"status": "Voice Agent SaaS is running"})


@app.route("/webhook/call", methods=["POST"])
def call_webhook():
    # In production, extract audio from request or Twilio webhook
    # This is just a placeholder
    transcript = "Hello, I have a toothache. Can I book an appointment?"

    # Call OpenAI for response
    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": "You are a helpful receptionist at a dental clinic."},
                  {"role": "user", "content": transcript}]
    )
    reply_text = response.choices[0].message["content"]

    # Convert text to speech with ElevenLabs
    audio = requests.post(
        "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream".format(voice_id="EXAVITQu4vr4xnSDxMaL"),
        headers={
            "xi-api-key": ELEVENLABS_API_KEY,
            "Content-Type": "application/json"
        },
        json={
            "text": reply_text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
    )

    with open("response.mp3", "wb") as f:
        f.write(audio.content)

    return jsonify({"response_text": reply_text})


if __name__ == "__main__":
    app.run(debug=True)
