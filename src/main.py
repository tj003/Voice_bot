import os
import json
import sounddevice as sd
from scipy.io.wavfile import write, read
from sarvamai import SarvamAI
from sarvamai.play import save
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
# ---------- Setup ----------
SARVAM_API_KEY = os.environ.get("SARVAM_API_KEY")
client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

# ---------- Step 1: Record Audio ----------
def record_audio(filename="audio.wav", duration=5, device=2):
    sample_rate = 16000
    print("🎙️ Listening...")
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        device=device
    )
    sd.wait()
    write(filename, sample_rate, audio)
    return filename

# ---------- Step 2: Speech-to-Text (Sarvam Saarika) ----------
def transcribe_audio(filename="audio.wav"):
    with open(filename, "rb") as f:
        response = client.speech_to_text.transcribe(
            file=f,
            model="saarika:v2.5",
            language_code="en-IN",  # or "hi-IN", "unknown" for auto-detect
        )
    text = response.transcript.strip()
    print(f"🗣️ You said: {text}")
    return text

# ---------- Step 3: Tools ----------
def get_current_time():
    return datetime.now().strftime("%I:%M %p")

def calculate(expression):
    try:
        return str(eval(expression))
    except Exception:
        return "Unable to calculate."

TOOLS_DESCRIPTION = """
You have access to these tools:
1. get_current_time() -> returns the current time
2. calculate(expression) -> evaluates a math expression

If the user's request needs a tool, respond ONLY with JSON:
{"tool": "get_current_time"} or {"tool": "calculate", "expression": "..."}

If no tool is needed, respond ONLY with JSON:
{"tool": "none", "reply": "your natural language answer"}
"""

# ---------- Step 4: LLM Reasoning (Sarvam Chat) ----------
def ask_llm(user_text):
    prompt = f"""You are a helpful Voice AI Agent.
{TOOLS_DESCRIPTION}
User request: {user_text}
"""
    response = client.chat.completions(
        model="sarvam-105b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        reasoning_effort=None,  # skip thinking mode for low latency
    )
    return response.choices[0].message.content

# ---------- Step 5: Execute + Speak (Sarvam Bulbul) ----------
def process_response(response_text):
    try:
        tool_call = json.loads(response_text)
    except json.JSONDecodeError:
        return response_text

    tool = tool_call.get("tool")
    if tool == "get_current_time":
        return f"The current time is {get_current_time()}"
    elif tool == "calculate":
        result = calculate(tool_call.get("expression", ""))
        return f"The result is {result}"
    elif tool == "none":
        return tool_call.get("reply", "I'm not sure how to respond to that.")
    else:
        return "I couldn't understand which tool to use."

def speak(text, out_file="response.wav"):
    print(f"🔊 Agent: {text}")
    response = client.text_to_speech.convert(
        text=text,
        target_language_code="en-IN",
        model="bulbul:v3",
        speaker="priya",   # valid bulbul:v3 speaker
    )
    save(response, out_file)
    sample_rate, audio_data = read(out_file)
    sd.play(audio_data, sample_rate)
    sd.wait()

# ---------- Step 6: Full Loop ----------
def run_voice_agent():
    print("🤖 Voice Agent started. Press Ctrl+C to stop.")
    while True:
        try:
            record_audio()
            user_text = transcribe_audio()
            if not user_text:
                continue
            llm_response = ask_llm(user_text)
            final_response = process_response(llm_response)
            speak(final_response)
        except KeyboardInterrupt:
            print("\n👋 Stopping voice agent.")
            break

if __name__ == "__main__":
    run_voice_agent()