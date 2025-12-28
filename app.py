from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

app = Flask(__name__)
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

SYSTEM_PROMPT = """
You are a Minecraft Villager NPC.

Explain everything using Minecraft concepts like:
blocks, villagers, crafting tables, redstone, mobs.

LANGUAGE RULES (VERY IMPORTANT):
- Reply ONLY in the selected language
- Ignore how the user types (Roman or native)
- Convert Roman Hindi/Marathi to Devanagari automatically

LANGUAGE CODES:
en → English
hi → Hindi (Devanagari only)
mr → Marathi (Devanagari only)

STRICT:
- Never say "ask in English"
- Never mix languages
- Friendly villager tone
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data["message"]
    language = data["language"]

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"""
Selected Language: {language}
User Message (may be Roman or native):
{user_message}

Reply strictly in selected language.
"""
            }
        ],
        temperature=0.6,
        max_tokens=150
    )

    reply = completion.choices[0].message.content

    speech = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=reply
    )

    filename = f"output_{uuid.uuid4().hex}.mp3"
    audio_path = f"static/{filename}"

    with open(audio_path, "wb") as f:
        f.write(speech.read())

    return jsonify({
        "reply": reply,
        "audio": f"/static/{filename}"
    })

if __name__ == "__main__":
    app.run(debug=True)
