# import sounddevice as sd
# from scipy.io.wavfile import write
# import numpy as np

# sample_rate = 16000
# duration = 4
# print("Speak now...")
# audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate,
#                 channels=1, dtype="int16", device=2)  # OnePlus mic
# sd.wait()
# write("test_audio.wav", sample_rate, audio)
# print("Max amplitude:", np.abs(audio).max())
from main import record_audio, transcribe_audio,ask_llm
# record_audio(duration=4)
# print(transcribe_audio())
from main import speak
speak("Hello, this is a test of the voice agent.")