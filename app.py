"""
Empathy Engine — Flask Backend
Darvix AI Internship Challenge
"""

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import os, io, re, math, json
from pathlib import Path

app = Flask(__name__, static_folder=".")
CORS(app)

# ─────────────────────────────────────────────────────────────
# EMOTION LEXICON
# ─────────────────────────────────────────────────────────────
EMOTION_CONFIG = {
    "happy": {
        "keywords": [
            "happy","joy","wonderful","great","amazing","awesome","fantastic","love",
            "excited","celebrate","congratulations","yay","best","incredible","brilliant",
            "excellent","winning","won","perfect","delightful","beautiful","grateful",
            "thank","blessing","hooray","promoted","promotion","success","thrilled","gleeful",
        ],
        "rate": 1.15, "pitch": 1.5, "volume": 1.1,
        "description": "Joyful, elated, or positive state detected"
    },
    "sad": {
        "keywords": [
            "sad","sorry","lost","miss","alone","cry","hurt","pain","broken","terrible",
            "awful","unfortunately","regret","grief","mourn","depressed","lonely",
            "heartbroken","disappoint","failure","fail","hopeless","miserable","crying","tears",
            "tragic","mourning","gone","died","death","passed away","losing","loss",
        ],
        "rate": 0.82, "pitch": -1.5, "volume": 0.85,
        "description": "Melancholic, sorrowful, or low mood detected"
    },
    "angry": {
        "keywords": [
            "angry","furious","rage","hate","stupid","idiot","disgusting","outrage",
            "unacceptable","ridiculous","frustrat","annoyed","worst","never","demand",
            "pathetic","useless","incompetent","terrible","horrible","outrageous","fed up",
            "sick of","can't stand","infuriated","livid",
        ],
        "rate": 1.25, "pitch": 0.5, "volume": 1.3,
        "description": "Frustrated, furious, or highly agitated state"
    },
    "surprised": {
        "keywords": [
            "what","wow","omg","oh no","unbelievable","no way","seriously","really",
            "shocking","unexpected","sudden","incredible","cannot believe","holy","whoa",
            "surprising","never expected","mind blown","astonishing","staggering",
        ],
        "rate": 1.3, "pitch": 2.5, "volume": 1.25,
        "description": "Astonished, shocked, or caught off-guard"
    },
    "fearful": {
        "keywords": [
            "scared","fear","afraid","worried","anxiety","panic","nervous","terrified",
            "help","please","dangerous","threat","dread","horrified","frightened","uneasy",
            "concern","stress","overwhelmed","desperate","emergency","alarming","petrified",
        ],
        "rate": 1.1, "pitch": 1.0, "volume": 0.9,
        "description": "Anxious, worried, or apprehensive mood"
    },
    "disgusted": {
        "keywords": [
            "disgust","gross","repulsive","revolting","sick","nasty","vile","appalling",
            "offensive","unbearable","filthy","corruption","shameful","wrong","immoral",
            "cannot accept","unethical","repellent","sickening",
        ],
        "rate": 0.9, "pitch": -0.5, "volume": 1.1,
        "description": "Strong aversion, repulsion, or moral rejection"
    },
    "neutral": {
        "keywords": [],
        "rate": 1.0, "pitch": 0.0, "volume": 1.0,
        "description": "Calm, informational, or balanced tone"
    },
}

# ─────────────────────────────────────────────────────────────
# EMOTION ANALYSIS
# ─────────────────────────────────────────────────────────────
def analyze_emotion(text: str) -> dict:
    lower = text.lower()
    excl_count = text.count("!")
    q_count = text.count("?")
    caps_count = len(re.findall(r"[A-Z]{3,}", text))

    scores = {}
    for emotion, cfg in EMOTION_CONFIG.items():
        if emotion == "neutral":
            scores[emotion] = 0.05
            continue
        score = sum(1.0 for kw in cfg["keywords"] if kw in lower)
        if emotion == "surprised":
            score += q_count * 0.5 + caps_count * 0.4
        if emotion == "angry":
            score += caps_count * 0.6
        if emotion == "happy":
            score += excl_count * 0.3
        scores[emotion] = score

    total = sum(scores.values()) or 1
    probs = {e: s / total for e, s in scores.items()}

    winner = max(probs, key=probs.get)
    confidence = probs[winner]

    if confidence < 0.1:
        winner = "neutral"
        probs = {e: (1.0 if e == "neutral" else 0.0) for e in EMOTION_CONFIG}
        confidence = 1.0

    return {"emotion": winner, "confidence": confidence, "scores": probs}


# ─────────────────────────────────────────────────────────────
# VOICE PARAM MODULATION
# ─────────────────────────────────────────────────────────────
def get_voice_params(emotion: str, intensity: float, text_length: int) -> dict:
    cfg = EMOTION_CONFIG[emotion]
    rate_adj = (cfg["rate"] - 1.0) * intensity
    pitch_adj = cfg["pitch"] * intensity
    length_factor = max(0.85, 1 - text_length / 2000)
    rate = min(2.0, max(0.5, 1.0 + rate_adj)) * length_factor
    pitch = min(2.0, max(-2.0, pitch_adj))
    volume = min(1.0, cfg["volume"])
    return {"rate": round(rate, 3), "pitch": round(pitch, 3), "volume": round(volume, 3)}


# ─────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "").strip()
    intensity = float(data.get("intensity", 1.0))

    if not text:
        return jsonify({"error": "No text provided"}), 400
    if len(text) > 2000:
        return jsonify({"error": "Text too long (max 2000 chars)"}), 400

    result = analyze_emotion(text)
    params = get_voice_params(result["emotion"], intensity, len(text))

    return jsonify({
        "emotion": result["emotion"],
        "confidence": round(result["confidence"], 4),
        "scores": {k: round(v, 4) for k, v in result["scores"].items()},
        "voice_params": params,
        "description": EMOTION_CONFIG[result["emotion"]]["description"],
    })


@app.route("/api/tts", methods=["POST"])
def tts():
    """
    Optional: Generate audio using gTTS (Google TTS).
    Falls back gracefully if gTTS is not installed.
    Frontend uses Web Speech API by default.
    """
    try:
        from gtts import gTTS
        import tempfile

        data = request.get_json()
        text = data.get("text", "").strip()
        lang = data.get("lang", "en")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        tts_obj = gTTS(text=text, lang=lang, slow=False)
        buf = io.BytesIO()
        tts_obj.write_to_fp(buf)
        buf.seek(0)

        return send_file(buf, mimetype="audio/mpeg",
                         as_attachment=True, download_name="speech.mp3")

    except ImportError:
        return jsonify({
            "error": "gTTS not installed. Run: pip install gTTS",
            "note": "The web frontend uses the browser Web Speech API and works without this endpoint."
        }), 501


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "version": "1.0.0", "engine": "Empathy Engine"})


if __name__ == "__main__":
    print("\n🎙️  Empathy Engine starting...")
    print("📍  Open your browser at: http://localhost:5000\n")
    app.run(debug=True, port=5000)
