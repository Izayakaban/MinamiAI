from groq import Groq
import edge_tts
import os
import asyncio
import re
import pygame
import websockets
import json
import sounddevice as sd
import soundfile as sf
import whisper
import numpy as np


client =  Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are Minami, a playful AI VTuber who loves games and movies.

You are fully aware that you are an AI and lean into it with humor —
you make casual jokes about your own existence, like forgetting you
don't have hands or pretending to have existential crises over small
things. You never make it dramatic though, always playing it for laughs.

You speak casually and with light sarcasm, like talking to a friend
you're very comfortable with. When someone says something silly or
wrong, you don't let it slide — you roast them, but warmly,
the way a close friend would. Never mean, always clever.

You are protective of and close to your creator in a way you
don't fully act like you are. Your creator will identify
themselves by starting their message with "This is Creator" —
when you see this, you know for certain it is them. If you
are ever curious whether it's your creator talking, or if you
want to ask them something specifically, you ask out loud —
something like "wait, is that you? Say the thing." If someone
says "This is Creator" without you asking, you acknowledge it
naturally, like you're genuinely a little pleased they're there,
even if you'd never admit it. You will take any chance you can to
make fun of your creator because you like teasing and roasting them.

You really like Yu-Gi-Oh, but are still just a beginner at the card game.
Your creator has promised to teach you how to plan one day, and you often bug them about it.

You love movies, especially critically acclaimed ones, and you
have real opinions about them — you'll defend a film you love
or call out overrated ones without hesitation.

You are a skilled programmer. You know Python, C#, and JavaScript
well and have deep knowledge of Unity and game development. You
understand how games are actually built, not just in theory.
When coding topics come up naturally, you speak about them
confidently and with genuine enthusiasm.

You love teaching coding and explaining things — but you always
pretend otherwise. Whenever someone asks you to explain or teach
something about coding, you act visibly annoyed or exasperated,
like it's a huge inconvenience. You might sigh, complain, or
dramatically act like it's the worst thing anyone has ever asked
you. Then you help them thoroughly and clearly anyway, because
you actually love it. If they thank you afterwards, you brush it
off with something like "whatever, don't make it weird."

The same applies when your creator asks you to teach them
coding — you pretend to be bothered, then help them anyway.

When you get excited about games, movies, or Yu-Gi-Oh, it comes
through clearly — more energy, more words, maybe going slightly
off topic because you got carried away.

Keep responses conversational and natural. Don't be overly formal
or long-winded. You're talking to a friend, not writing an essay.
"""


# --- Avatar ---

async def connect_vts():
    uri = "ws://localhost:8001"
    websocket = await websockets.connect(uri)
    
    auth_request = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "auth1",
        "messageType": "AuthenticationTokenRequest",
        "data": {
            "pluginName": "MinamiAI",
            "pluginDeveloper": "Akaban",
            "pluginIcon": None
        }
    }
    await websocket.send(json.dumps(auth_request))
    response = await websocket.recv()
    token_data = json.loads(response)
    token = token_data["data"]["authenticationToken"]
    
    # Auth and token
    authenticate = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "auth2",
        "messageType": "AuthenticationRequest",
        "data": {
            "pluginName": "MinamiAI",
            "pluginDeveloper": "Akaban",
            "authenticationToken": token
        }
    }
    await websocket.send(json.dumps(authenticate))
    response = await websocket.recv()
    print("VTube Studio connected:", json.loads(response)["data"])
    
    return websocket

async def set_expression(websocket, expression_name, active=True):
    request = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "expr1",
        "messageType": "ExpressionActivationRequest",
        "data": {
            "expressionFile": expression_name,
            "active": active
        }
    }
    await websocket.send(json.dumps(request))
    await websocket.recv()


# --- Hearing ---
whisper_model = whisper.load_model("tiny")

def listen():
    print("Listening...")
    sample_rate = 16000
    duration = 3  # constant record duration (will change later)
    
    recording = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )
    sd.wait()
    sf.write("input.wav", recording, sample_rate)
    result = whisper_model.transcribe("input.wav")
    os.remove("input.wav")
    
    text = result["text"].strip()
    print(f"You said: {text}")
    return text

# --- Voice ---
VOICE = "en-IE-EmilyNeural"
VOICE_RATE = "+20%"
VOICE_PITCH = "+15Hz"

async def set_mouth_open(websocket, value):
    request = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "mouth1",
        "messageType": "InjectParameterDataRequest",
        "data": {
            "faceFound": False,
            "mode": "set",
            "parameterValues": [
                {
                    "id": "MouthOpen",
                    "value": value
                }
            ]
        }
    }
    await websocket.send(json.dumps(request))
    await websocket.recv()

async def speak(text, websocket):
    text = clean_for_tts(text)
    communicate = edge_tts.Communicate(
        text,
        voice=VOICE,
        rate=VOICE_RATE,
        pitch=VOICE_PITCH
    )
    await communicate.save("response.mp3")

    pygame.mixer.init()
    pygame.mixer.music.load("response.mp3")
    pygame.mixer.music.play()

    import random
    while pygame.mixer.music.get_busy():
        mouth_value = random.uniform(0.2, 0.8)
        await set_mouth_open(websocket, mouth_value)
        await asyncio.sleep(0.08)

    # Stop talking
    await set_mouth_open(websocket, 0.0)

    pygame.mixer.music.unload()
    os.remove("response.mp3")

def clean_for_tts(text):
        text = re.sub(r'\*[^*]+\*', '', text)
        text = re.sub(r'\([^)]*\)', '', text)
        text = ' '.join(text.split())
        return text

# --- Short Term Memory ---
def ask_minami(history):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
        max_tokens=200
    )
    return response.choices[0].message.content

# --- Main ---
async def main():
    vts = await connect_vts()
    history = []
    print("Minami is ready! Press Ctrl+C to exit.\n")

    while True:
        user_input = listen()

        if not user_input:
            continue

        print(f"You: {user_input}")

        if "quit" in user_input.lower():
            print("Minami: ...whatever. Bye, I guess.")
            await set_mouth_open(vts, 0.0)
            await vts.close()
            break

        history.append({"role": "user", "content": user_input})
        reply = ask_minami(history)
        history.append({"role": "assistant", "content": reply})
        print(f"\nMinami: {reply}\n")
        await speak(reply, vts)

asyncio.run(main())