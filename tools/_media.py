"""Shared FFmpeg process and event readers for the kit's local tools."""
import json
import math
import re
import subprocess


def probe(path, count_frames=False):
    flags = ["-count_frames"] if count_frames else []
    result = subprocess.run(
        ["ffprobe", "-v", "error", *flags, "-show_format", "-show_streams", "-of", "json",
         str(path.resolve())],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def analyze(path, *arguments):
    command = [
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", str(path),
        *arguments, "-f", "null", "-",
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        lines = result.stderr.strip().splitlines()
        raise ValueError(lines[-1] if lines else "FFmpeg analysis failed.")
    return result.stderr


def event_ranges(log, key, duration):
    """Parse the start/end events FFmpeg emits for silences and freezes."""
    start = None
    pattern = rf"{key}_(start|end):\s*(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)"
    for event, value in re.findall(pattern, log, re.IGNORECASE):
        seconds = float(value)
        if event == "start":
            start = max(0.0, seconds)
        elif start is not None:
            yield start, seconds
            start = None
    if start is not None:
        yield start, duration


def audio_duration(path):
    info = probe(path)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if audio is None:
        raise ValueError("Expected an audio stream.")
    return float(audio.get("duration") or info["format"]["duration"])


def voice_gaps(path, minimum, noise=-45):
    length = audio_duration(path)
    log = analyze(
        path, "-map", "0:a:0", "-af", f"silencedetect=n={noise}dB:d={minimum}", "-vn",
    )
    # Only internal gaps count. Head and tail padding belong to the edit.
    return length, [
        (start, end) for start, end in event_ranges(log, "silence", length)
        if start > 0.002 and end < length - 0.002
    ]


def loudness(path):
    log = analyze(path, "-map", "0:a:0", "-af", "ebur128=peak=true", "-vn")
    summary = log.rsplit("Summary:", 1)[-1]
    integrated = re.search(r"^\s*I:\s*([\d.+-]+) LUFS", summary, re.MULTILINE)
    peak = re.search(r"^\s*Peak:\s*([\d.+-]+|-inf) dBFS", summary, re.MULTILINE)
    if not integrated or not peak:
        raise ValueError("FFmpeg returned no EBU R128 loudness summary.")
    return float(integrated[1]), float(peak[1])


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Expected a finite number.")
    return number


def finite_seconds(value):
    seconds = finite_number(value)
    if seconds < 0:
        raise ValueError("Expected finite, nonnegative seconds.")
    return seconds
