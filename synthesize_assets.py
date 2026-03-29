import os
import wave
import math
import struct
import random

def synthesize_wav(filename, duration, func, sample_rate=44100):
    """Synthesize a mono .wav file given a time-based lambda function."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    audio_dir = os.path.join(base_dir, "assets", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    filepath = os.path.join(audio_dir, filename)
    num_samples = int(duration * sample_rate)
    
    wav_file = wave.open(filepath, 'w')
    wav_file.setparams((1, 2, sample_rate, num_samples, 'NONE', 'not compressed'))
    
    max_amp = 32767.0
    for i in range(num_samples):
        t = float(i) / sample_rate
        # Func should return value between -1 and 1
        sample_float = func(t)
        # Envelope to avoid popping clicks at the start/end
        fade_in = min(1.0, t / 0.05)
        fade_out = min(1.0, (duration - t) / 0.05)
        sample_float = sample_float * fade_in * fade_out
        
        # Clamp
        sample_float = max(-1.0, min(1.0, sample_float))
        sample = int(sample_float * max_amp)
        wav_file.writeframesraw(struct.pack('<h', sample))
        
    wav_file.close()
    print(f"Generated {filename}")

def generate_audio():
    # 1. ambient_drone.wav (Low rumbling drone)
    synthesize_wav("ambient_drone.wav", 4.0, lambda t: (math.sin(2 * math.pi * 50 * t) + math.sin(2 * math.pi * 55 * t)) * 0.3)

    # 2. pickup_sparkle.wav (High-pitch quick decay)
    synthesize_wav("pickup_sparkle.wav", 0.5, lambda t: math.sin(2 * math.pi * 800 * t) * math.exp(-t * 10))

    # 3. omen_chord.wav (Spooky dissonant chord)
    synthesize_wav("omen_chord.wav", 1.5, lambda t: (math.sin(2 * math.pi * 200 * t) + math.sin(2 * math.pi * 215 * t) + math.sin(2 * math.pi * 233 * t)) * 0.3 * math.exp(-t * 2))

    # 4. door_warp.wav (Frequency sweep down)
    synthesize_wav("door_warp.wav", 1.0, lambda t: math.sin(2 * math.pi * (400 - 300 * t) * t) * math.exp(-t * 3))

    # 5. haunt_scream.wav (Harsh high-frequency dissonance/noise)
    synthesize_wav("haunt_scream.wav", 2.0, lambda t: (random.uniform(-1, 1) * 0.5 + math.sin(2 * math.pi * 1000 * t) * 0.5) * math.exp(-t * 2))

    # 6. chase_music.wav (Fast rhythmic pulsating bass)
    synthesize_wav("chase_music.wav", 1.0, lambda t: math.sin(2 * math.pi * 90 * t) * (0.5 + 0.5 * math.sin(2 * math.pi * 8 * t)))

    # 7. heartbeat.wav (Double thump)
    def heartbeat(t):
        thump1 = math.exp(-((t*10 - 1)**2))
        thump2 = math.exp(-((t*10 - 4)**2))
        return math.sin(2 * math.pi * 60 * t) * (thump1 + thump2 * 0.8)
    synthesize_wav("heartbeat.wav", 1.0, heartbeat)

    # 8. altar_seal.wav (Uplifting major chord)
    synthesize_wav("altar_seal.wav", 1.5, lambda t: (math.sin(2 * math.pi * 300 * t) + math.sin(2 * math.pi * 375 * t) + math.sin(2 * math.pi * 450 * t)) * 0.3 * math.exp(-t * 2))

    # 9. victory.wav (Triumphant major arpeggio)
    def victory(t):
        freq = 300 if t < 0.5 else (375 if t < 1.0 else 450)
        return math.sin(2 * math.pi * freq * t) * math.exp(-(t % 0.5) * 4) * 0.6
    synthesize_wav("victory.wav", 2.5, victory)

    # 10. defeat.wav (Slow descending doom)
    synthesize_wav("defeat.wav", 3.0, lambda t: math.sin(2 * math.pi * (150 - 30 * t) * t) * math.exp(-t))

def generate_model():
    """Generates a crude Spiked Crystal 'boss.obj' file for the monster."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_dir = os.path.join(base_dir, "assets", "models")
    os.makedirs(model_dir, exist_ok=True)
    
    obj_path = os.path.join(model_dir, "boss.obj")
    
    # A simple crystalline diamond-like shape
    obj_data = """
v 0 2 0
v -1 0 1
v 1 0 1
v 1 0 -1
v -1 0 -1
v 0 -2 0
f 1 2 3
f 1 3 4
f 1 4 5
f 1 5 2
f 6 3 2
f 6 4 3
f 6 5 4
f 6 2 5
"""
    with open(obj_path, 'w') as f:
        f.write(obj_data)
    print("Generated boss.obj")

if __name__ == "__main__":
    generate_audio()
    generate_model()
    print("All synthesized assets have been placed in the assets folder!")
