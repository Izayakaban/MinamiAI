# MinamiAI 🎀

An AI-powered VTuber companion built with Python. Minami is a playful, sarcastic AI with a deep love for Yu-Gi-Oh!, movies, and coding — and she is fully aware she is an AI. She listens to your voice, responds with her own personality, speaks out loud, and moves her mouth in VTube Studio in real time.

---

## What Minami Can Do

- Listens to your voice via microphone
- Responds with a consistent, hand-crafted personality
- Speaks back using a custom TTS voice
- Controls her avatar's mouth movement live in VTube Studio
- Recognizes her creator (potentially you) via a passphrase (`This is Creator`)
- Remembers the full conversation context within a session

---

## Requirements

### Hardware
- Windows PC (this project will not work cleanly from WSL — run everything natively on Windows)
- Microphone or headset
- At least 8GB RAM

### Software
- [Python 3.11.9 (64-bit)](https://python.org/downloads) — use this version specifically
- [VTube Studio](https://store.steampowered.com/app/1325860/VTube_Studio/) (Steam)
- [VB-Audio Virtual Cable](https://vb-audio.com/Cable/) — for audio routing to VTube Studio lip sync
- [Git](https://git-scm.com)

### Accounts
- [Groq](https://console.groq.com) — free API key required (no credit card needed)

---

## Installation

1. Clone the repository:
```powershell
git clone https://github.com/Izayakaban/MinamiAI.git
cd MinamiAI
```

2. Install Python dependencies:
```powershell
py -3.11 -m pip install groq edge-tts pygame websockets sounddevice soundfile openai-whisper numpy
```

3. Set your Groq API key as an environment variable:
```powershell
setx GROQ_API_KEY "your-key-here"
```
Close and reopen PowerShell after running this — environment variables don't load until you start a new session.

---

## VTube Studio Setup

1. Enable the Plugin API:
- Open VTube Studio
- Go to Settings → Plugin API
- Toggle **"Start API (allow plugins)"** ON
- Make sure port is set to `8001`

2. Load a model:
- The script requires a model to be loaded before connecting
- Any Live2D model works, but make sure it has a `MouthOpen` tracking parameter for lip sync to function

3. Mouth movement setup:
- Go to your model's parameters
- Find **Mouth Open**
- Confirm its Input is set to `MouthOpen` — this is what the script controls directly via the API

4. Audio routing for lip sync (optional):
- In Windows Volume Mixer, set Python's output to **CABLE Input (VB-Audio Virtual Cable)**
- In VTube Studio microphone settings, set input to **CABLE Output (VB-Audio Virtual Cable)**
- Enable **Preview microphone audio** in VTube Studio to hear Minami through your headphones

> **Note:** If you experience audio static when routing through VB-Cable, route Python's audio directly to your headphones instead. Mouth movement will still work via the API regardless of audio routing.

---

## Running Minami

Open PowerShell in the MinamiAI folder:

```powershell
py -3.11 prototypeAI.py
```

Make sure VTube Studio is open and the API is enabled before running. The first time you connect, VTube Studio will show a popup asking to allow the plugin — click "Allow".

The first run will also download the Whisper `tiny.en` model (~75MB). This only happens once.

---

## Talking to Minami

Once running, just speak into your microphone. Minami listens for a few seconds, transcribes what you said, thinks of a response, and speaks back.

To exit: say "quit" or press `Ctrl+C`

Creator passphrase: Start your message with `This is Creator` and Minami will recognize you as her creator and respond accordingly.

---

## Known Issues & Quirks

WSL users: This project was originally developed in WSL but the audio and VTube Studio connection do not work reliably from WSL. Run everything natively on Windows.

First connection after restart: VTube Studio may ask to allow the plugin again after a reboot. This is normal, so just click Allow.

WebSocket disconnects: If VTube Studio drops the connection mid-conversation, the script will attempt to reconnect automatically. If it fails it will continue running without avatar control.

Whisper latency: There is a natural delay while Whisper transcribes your voice. Using the `tiny.en` model keeps this as fast as possible on lower-end hardware.

Python version: Only Python 3.11 is confirmed to work. If you have multiple Python versions installed, always use `py -3.11` explicitly.

---

## Project Structure

```
MinamiAI/
├── prototypeAI.py    # Main script — AI brain, voice, avatar connection
├── testMouth.py      # Standalone test script for VTube Studio mouth control
├── .gitignore        # Excludes API keys, temp audio files, token
└── README.md
```

---

## How It Works

```
Your voice → Whisper (speech-to-text)
          → Groq API / Llama 3.1 (AI response)
          → Edge TTS (text-to-speech)
          → Pygame (audio playback)
          → VTube Studio API (mouth movement)
```

Each component is its own function in `prototypeAI.py` and can be swapped out independently.

---

## Customization

**Change the voice:** Update `VOICE`, `VOICE_RATE`, and `VOICE_PITCH` constants at the top of the script. Run `edge_tts --list-voices` to see all available voices.

**Change the AI model:** Update the `model` field in `ask_minami()`. Any model available on Groq works as a drop-in replacement.

**Change the personality:** Edit `SYSTEM_PROMPT`. The prompt is heavily documented in comments throughout the project's development history.

**Change recording duration:** Update `duration` in the `listen()` function. Default is 3 seconds.

---

## Future Plans

- Voice activity detection for lower latency input
- Expression triggers based on conversation content
- Persistent memory between sessions
- Upgrade to a higher quality TTS voice
- Larger AI model on higher-spec hardware
