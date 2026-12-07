"""Align script captions to word timings and make a face-aware layout plan."""
import argparse
import json
from pathlib import Path
import re

from _media import finite_seconds

WIDTH = 1080
HEIGHT = 1920


def words(text):
    return re.findall(r"[^\W_]+", text.casefold().replace("’", "'").replace("'", ""))


def group_script(script, max_words):
    for line in script.splitlines():
        phrase = []
        for word in line.split():
            phrase.append(word)
            if len(phrase) >= max_words or word.endswith((".", "?", "!")):
                yield " ".join(phrase)
                phrase = []
        if phrase:
            yield " ".join(phrase)


def load_timings(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data["words"] if isinstance(data, dict) else data
    tokens = []
    previous = 0
    for row in rows:
        start, end = finite_seconds(row["start"]), finite_seconds(row["end"])
        if start < previous or end <= start:
            raise ValueError("Word timestamps must be ordered and have positive duration.")
        tokens.extend((word, start, end) for word in words(row["word"]))
        previous = start
    if not tokens:
        raise ValueError("Word timings are empty.")
    return tokens


def timed_phrases(phrases, tokens):
    offset = 0
    for phrase in phrases:
        expected = words(phrase)
        if not expected:
            continue
        batch = tokens[offset:offset + len(expected)]
        if expected != [word for word, _, _ in batch]:
            spoken = " ".join(word for word, _, _ in batch)
            raise ValueError(f"Script and speech differ near '{phrase}' (timings say '{spoken}').")
        offset += len(expected)
        start, end = batch[0][1], batch[-1][2]
        if offset < len(tokens):
            end = min(end + 0.12, tokens[offset][1])
        if end <= start:
            raise ValueError(f"Check word times at '{phrase}'.")
        yield phrase, start, end
    if offset != len(tokens):
        raise ValueError("The word timings contain speech beyond the script.")


def overlaps(start, end, region):
    return start < region["end"] and end > region["start"]


def layout(phrases, regions, fps):
    for phrase, start, end in phrases:
        active = [item for item in regions.get("faces", []) if overlaps(start, end, item)]
        for center_y in (0.8, 0.24, 0.64, 0.42):
            # Protect the full 84%-wide caption band and a small vertical margin.
            if all(
                x >= 0.92 or x + w <= 0.08 or y >= center_y + 0.07 or y + h <= center_y - 0.07
                for x, y, w, h in [face["box"] for face in active]
            ):
                break
        else:
            raise ValueError(f"Place caption '{phrase}' at {start:.2f}s manually. All slots cross faces.")
        shaded = any(
            overlaps(start, end, item) and abs(center_y - item.get("center_y", 0.8)) <= 0.04
            for item in regions.get("bright", [])
        )
        first, after = round(start * fps), round(end * fps)
        if first >= after:
            raise ValueError(f"Caption '{phrase}' is shorter than one timeline frame.")
        yield {"text": phrase, "start": start, "end": end, "start_frame": first,
               "end_frame": after, "center_y": center_y, "local_shade": shaded}


def timestamp(seconds, precision):
    units = round(seconds * 10**precision)
    seconds, fraction = divmod(units, 10**precision)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    separator = "," if precision == 3 else "."
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}{separator}{fraction:0{precision}d}"


def write_captions(cues, prefix, font):
    srt = "\n\n".join(
        f"{i}\n{timestamp(cue['start'], 3)} --> {timestamp(cue['end'], 3)}\n{cue['text']}"
        for i, cue in enumerate(cues, 1)
    )
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Plain,{font},48,&H00F2F7F8,&H00F2F7F8,&H002B2420,&H4A1A1512,-1,0,0,0,100,100,0,0,1,2,2,5,86,86,0,1
Style: Shade,{font},48,&H00F2F7F8,&H00F2F7F8,&H66221915,&H66221915,-1,0,0,0,100,100,0,0,3,10,0,5,86,86,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    entries = []
    for cue in cues:
        style = "Shade" if cue["local_shade"] else "Plain"
        position = r"{\pos(%d,%d)}" % (WIDTH // 2, round(HEIGHT * cue["center_y"]))
        soft = "" if cue["local_shade"] else r"{\blur1.2}"
        text = cue["text"].replace("\\", "＼").replace("{", "｛").replace("}", "｝")
        entries.append(
            f"Dialogue: 0,{timestamp(cue['start'], 2)},{timestamp(cue['end'], 2)},"
            f"{style},,0,0,0,,{position}{soft}{text}"
        )
    outputs = {
        ".srt": srt + "\n",
        ".ass": header + "\n".join(entries) + "\n",
        ".json": json.dumps(cues, ensure_ascii=False, indent=2) + "\n",
    }
    paths = [prefix.with_suffix(ext) for ext in outputs]
    if any(path.exists() for path in paths):
        raise ValueError("Caption outputs already exist. Use a new prefix.")
    for path, content in zip(paths, outputs.values()):
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("script", type=Path, help="Plain text script broken into natural phrases.")
    cli.add_argument("word_timings", type=Path, help="JSON words with start/end seconds from the final voice.")
    cli.add_argument("output_prefix", type=Path, help="New path prefix for SRT, ASS, and JSON.")
    cli.add_argument("--layout", type=Path, help="Optional time ranges of face boxes and bright backgrounds.")
    cli.add_argument("--fps", type=finite_seconds, default=30)
    cli.add_argument("--words", type=int, default=6, help="Maximum words per phrase.")
    cli.add_argument("--font", default="Helvetica Neue", help="Installed font family for the ASS file.")
    args = cli.parse_args()
    if not args.fps or args.words < 1 or any(char in args.font for char in ",\r\n"):
        cli.error("Use a positive frame rate and phrase size and a plain font family.")
    try:
        regions = json.loads(args.layout.read_text(encoding="utf-8")) if args.layout else {}
        phrases = group_script(args.script.read_text(encoding="utf-8"), args.words)
        cues = list(layout(timed_phrases(phrases, load_timings(args.word_timings)), regions, args.fps))
        write_captions(cues, args.output_prefix, args.font)
    except (OSError, ValueError, KeyError, TypeError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
