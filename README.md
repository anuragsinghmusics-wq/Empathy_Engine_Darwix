# 🎙️ Empathy Engine — Emotional Voice AI

> *"Voice that feels what you mean."*  
> A Darvix AI Internship Challenge Submission

---

## 📌 Overview

**Empathy Engine** is a full-stack AI service that detects the emotional tone of any text and synthesizes speech that **dynamically matches that emotion** — adjusting rate, pitch, and volume to create a genuinely human-like vocal experience.

Unlike flat, robotic TTS systems, Empathy Engine maps detected emotion to a carefully designed set of vocal parameters, so a joyful message sounds *excited*, a sad message sounds *subdued*, and a surprised message sounds *startled* — just like a real human would speak.

---

## ✨ Features

| Feature | Status |
|--------|--------|
| Emotion detection (7 categories) | ✅ |
| Vocal parameter modulation (rate, pitch, volume) | ✅ |
| Intensity scaling | ✅ |
| Male & Female voice selection | ✅ |
| Session history with replay | ✅ |
| Full emotion confidence breakdown | ✅ |
| Live waveform visualizer | ✅ |
| REST API (`/api/analyze`) | ✅ |
| Optional server-side TTS via gTTS | ✅ |
| Single-file standalone mode (no server needed) | ✅ |

---

## 🎭 Detected Emotions

| Emotion | Rate | Pitch | Volume | Character |
|---------|------|-------|--------|-----------|
| 😄 Happy | 1.15× | +1.5 | 1.1× | Bright, energetic |
| 😔 Sad | 0.82× | -1.5 | 0.85× | Slow, subdued |
| 😡 Angry | 1.25× | +0.5 | 1.3× | Sharp, loud |
| 😲 Surprised | 1.30× | +2.5 | 1.25× | Fast, high-pitched |
| 😰 Fearful | 1.10× | +1.0 | 0.9× | Tense, hushed |
| 🤢 Disgusted | 0.90× | -0.5 | 1.1× | Flat, restrained |
| 😐 Neutral | 1.00× | 0.0 | 1.0× | Balanced |

---

## 🚀 Quick Start

### Option A — Zero-Setup (Open in Browser)

No server needed. Just open the HTML file directly:

```bash
open index.html
# or double-click index.html in your file explorer
```

The frontend uses the **Web Speech API** built into every modern browser — works instantly with no API keys or installs.

---

### Option B — Flask Backend (Full API Mode)

#### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/empathy-engine.git
cd empathy-engine
```

#### 2. Create and activate a virtual environment

```bash
# Create venv
python -m venv venv

# Activate (Mac/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

#### 3. Install dependencies

```bash
pip install -r requirements.txt
```

#### 4. Run the server

```bash
python app.py
```

#### 5. Open in browser

```
http://localhost:5000
```

---

## 🔌 REST API Reference

### `POST /api/analyze`

Analyze the emotion of a text string and receive vocal parameters.

**Request body:**
```json
{
  "text": "I just got promoted! This is the best day of my life!",
  "intensity": 1.5
}
```

**Response:**
```json
{
  "emotion": "happy",
  "confidence": 0.74,
  "description": "Joyful, elated, or positive state detected",
  "scores": {
    "happy": 0.74,
    "surprised": 0.14,
    "neutral": 0.05,
    "sad": 0.03,
    "angry": 0.02,
    "fearful": 0.01,
    "disgusted": 0.01
  },
  "voice_params": {
    "rate": 1.18,
    "pitch": 2.25,
    "volume": 1.1
  }
}
```

### `POST /api/tts`

Generate an `.mp3` audio file using Google TTS (requires `gTTS` package).

**Request body:**
```json
{
  "text": "Hello, world!",
  "lang": "en"
}
```

**Response:** Binary `.mp3` audio file

### `GET /api/health`

Health check endpoint.

---

## 🧠 Design Choices: Emotion → Voice Mapping

### Emotion Detection Strategy

The engine uses a **lexicon-based scoring system** enhanced with **prosodic signal detection**:

1. **Keyword Matching**: Each emotion has a curated vocabulary. Every match increments the raw score for that emotion.
2. **Prosodic Signals**: Exclamation marks boost `happy` and `surprised`. CAPS-LOCK words boost `angry` and `surprised`. Question marks boost `surprised`.
3. **Normalization**: All raw scores are converted to a probability distribution (0–1) summing to 1.
4. **Fallback**: If no emotion exceeds 10% confidence, the text is classified as `neutral`.

### Vocal Parameter Modulation

Each parameter is chosen to mimic natural human speech patterns:

- **Happy → Fast + High pitch**: Excited people talk faster and in a higher register.
- **Sad → Slow + Low pitch**: Grief physically slows speech and lowers vocal tone.
- **Angry → Fast + Loud**: Confrontational speech is forceful and quick.
- **Surprised → Very fast + Very high pitch**: Shock causes vocal register to spike upward.
- **Fearful → Slightly fast + Hushed**: Fear creates tension, slight acceleration, and reduced volume.
- **Disgusted → Slightly slow + Flat**: Revulsion creates clipped, restrained delivery.

### Intensity Scaling

The intensity multiplier (0.2× – 2.0×) scales the **delta from neutral** for rate and pitch. A 2× intensity on "happy" pushes rate and pitch much further than 1×, enabling:

> *"This is good."* → mild pitch/rate increase  
> *"This is THE BEST NEWS EVER!"* → dramatic pitch and rate surge

### Text-Length Adjustment

Longer texts receive a gentle rate reduction (max −15%) so the speaker doesn't race through long passages when the base emotion has a fast rate.

---

## 📁 Project Structure

```
empathy-engine/
├── index.html          # Full standalone web app (frontend)
├── app.py              # Flask backend + REST API
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🔧 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework for API endpoints |
| `flask-cors` | Cross-origin resource sharing |
| `gtts` | Server-side Google TTS audio generation |
| Browser Web Speech API | Primary TTS engine (built-in, no install) |

---

## 🎯 Stretch Goals Implemented

- ✅ **Granular Emotions** — 7 distinct emotions (happy, sad, angry, surprised, fearful, disgusted, neutral)
- ✅ **Intensity Scaling** — Slider from 0.2× to 2.0× modulates parameter deltas
- ✅ **Web Interface** — Full UI with live emotion display, confidence bars, waveform, and history
- ✅ **REST API** — Flask backend with `/api/analyze` endpoint
- ✅ **Session History** — Last 8 utterances saved with replay functionality
- ✅ **Gender Toggle** — Male and Female voice selection

---

## 🌐 Browser Support

| Browser | Status |
|---------|--------|
| Chrome / Edge | ✅ Full support |
| Firefox | ✅ Full support |
| Safari | ✅ Full support |
| Mobile Chrome/Safari | ✅ Supported |

---

## 📄 License

MIT — Feel free to use, modify, and distribute.

---

*Built with ❤️ for the Darvix AI Internship Challenge.*
