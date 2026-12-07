"""Create the original Paper Fold effect stem as 48 kHz mono PCM."""
from array import array
import argparse
import math
from pathlib import Path
import random
import sys
import wave


def make(output):
    sample_rate = 48000
    length = 12 * sample_rate
    samples = [0.0] * length
    rng = random.Random(58)

    # Each gesture comes from the same filtered noise source, shaped by the movement.
    gestures = [(0.06, 1.9, 0.105), (1.9, 0.8, 0.082), (3.2, 1.9, 0.077),
                (5.18, 1.08, 0.086), (6.7, 1.93, 0.086), (8.97, 0.52, 0.13),
                (9.47, 0.36, 0.065), (10.85, 0.92, 0.074)]
    for start, duration, gain in gestures:
        slow = 0.0
        fast = 0.0
        count = round(duration * sample_rate)
        offset = round(start * sample_rate)
        for index in range(min(count, length - offset)):
            noise = rng.uniform(-1, 1)
            slow += 0.018 * (noise - slow)
            fast += 0.24 * (noise - fast)
            phase = index / count
            envelope = math.sin(math.pi * phase) ** 1.3
            chatter = 0.52 + 0.48 * math.sin(phase * 70 + start) ** 2
            samples[offset + index] += (fast - slow) * envelope * chatter * gain
    for start, gain in [(2.78, 0.061), (6.25, 0.064), (9.27, 0.14)]:
        offset = round(start * sample_rate)
        for index in range(round(0.14 * sample_rate)):
            seconds = index / sample_rate
            envelope = math.exp(-55 * seconds) * min(1, seconds * 340)
            samples[offset + index] += gain * envelope * math.sin(math.tau * 103 * seconds)
    pcm = array("h", (round(sample * 5 * 32767) for sample in samples))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(output), "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(sample_rate)
        stream.writeframes(pcm.tobytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    make(cli.parse_args().output)
