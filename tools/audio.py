"""Tighten dry narration, master a voice stem, or duck beds under dialogue."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

from _media import analyze, finite_seconds, loudness, voice_gaps


def write_audio(arguments, output):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-n",
         *arguments, "-ar", "48000", "-c:a", "pcm_s24le", str(output)],
        check=True,
    )


def tighten(args):
    if not 0.04 <= args.keep < args.minimum:
        raise ValueError("--keep must be at least 0.04 s and shorter than --minimum.")
    duration, gaps = voice_gaps(args.source, args.minimum)
    cuts = [(start + args.keep / 2, end - args.keep / 2) for start, end in gaps]
    if cuts:
        starts = [0, *(end for _, end in cuts)]
        ends = [*(start for start, _ in cuts), duration]
        parts = [
            f"[0:a:0]atrim=start={start:.6f}:end={end:.6f},asetpts=PTS-STARTPTS[p{i}]"
            for i, (start, end) in enumerate(zip(starts, ends))
        ]
        labels = "".join(f"[p{i}]" for i in range(len(parts)))
        graph = ";".join([*parts, f"{labels}concat=n={len(parts)}:v=0:a=1[out]"])
        filters = ["-filter_complex", graph, "-map", "[out]"]
    else:
        filters = ["-map", "0:a:0"]
    write_audio(["-i", str(args.source), *filters], args.output)
    print(json.dumps({"removed_source_ranges": cuts, "output": str(args.output)}, indent=2))


def master(args):
    if not -30 <= args.lufs <= -10 or not -6 <= args.peak <= -0.1:
        raise ValueError("Choose a speech target from -30 to -10 LUFS and peak from -6 to -0.1 dBTP.")
    base = f"highpass=f=65,loudnorm=I={args.lufs}:TP={args.peak}:LRA=7"
    analysis = analyze(args.source, "-map", "0:a:0", "-af", base + ":print_format=json", "-vn")
    block = re.search(r'\{\s*"input_i".*?\}', analysis, re.DOTALL)
    if not block:
        raise ValueError("FFmpeg did not return a loudnorm analysis.")
    measured = json.loads(block[0])
    names = {"I": "input_i", "TP": "input_tp", "LRA": "input_lra", "thresh": "input_thresh"}
    if not all(math.isfinite(float(measured[key])) for key in names.values()):
        raise ValueError("The recording has no measurable speech. Check the source stem.")
    settings = "".join(f":measured_{name}={measured[key]}" for name, key in names.items())
    filters = base + settings + f":offset={measured['target_offset']}:linear=true"
    write_audio(["-i", str(args.source), "-map", "0:a:0", "-af", filters], args.output)
    integrated, peak = loudness(args.output)
    print(f"Mastered voice: {integrated:.1f} LUFS, {peak:.1f} dBTP. Verify the export again.")


def mix(args):
    beds = [(path, gain) for path, gain in [(args.music, -16), (args.effects, -10)] if path]
    stereo = "aformat=sample_rates=48000:channel_layouts=stereo"
    if not beds:
        write_audio(["-i", str(args.voice), "-map", "0:a:0", "-af", stereo], args.output)
        return
    arguments = ["-i", str(args.voice)]
    key_labels = "".join(f"[key{i}]" for i in range(len(beds)))
    graph = [f"[0:a:0]{stereo},asplit={len(beds) + 1}[dry]{key_labels}"]
    for i, (path, gain) in enumerate(beds):
        arguments.extend(["-i", str(path)])
        graph.extend([
            f"[{i+1}:a:0]{stereo},volume={gain}dB,apad[bed{i}]",
            f"[bed{i}][key{i}]sidechaincompress=threshold=0.035:ratio=7:"
            f"attack=18:release=280[duck{i}]",
        ])
    ducks = "".join(f"[duck{i}]" for i in range(len(beds)))
    graph.append(
        f"[dry]{ducks}amix=inputs={len(beds) + 1}:duration=first:normalize=0,"
        "alimiter=limit=0.82:level=0:latency=1[out]"
    )
    write_audio([*arguments, "-filter_complex", ";".join(graph), "-map", "[out]"], args.output)
    integrated, peak = loudness(args.output)
    print(f"Mix: {integrated:.1f} LUFS, {peak:.1f} dBTP. Listen for masked words and verify the export.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    trim = commands.add_parser("tighten", help="Shorten internal dry voice gaps and print removed ranges.")
    trim.add_argument("source", type=Path)
    trim.add_argument("output", type=Path)
    trim.add_argument(
        "--minimum",
        type=finite_seconds,
        required=True,
        help="Shorten internal pauses at or above this many seconds. Your pacing choice.",
    )
    trim.add_argument("--keep", type=finite_seconds, default=0.16)
    trim.set_defaults(run=tighten)
    voice = commands.add_parser("master", help="High-pass and two-pass loudness normalization.")
    voice.add_argument("source", type=Path)
    voice.add_argument("output", type=Path)
    voice.add_argument("--lufs", type=float, default=-17)
    voice.add_argument("--peak", type=float, default=-1.5)
    voice.set_defaults(run=master)
    blend = commands.add_parser("mix", help="Mix aligned beds under a voice with sidechain ducking.")
    blend.add_argument("voice", type=Path)
    blend.add_argument("output", type=Path)
    blend.add_argument("--music", type=Path)
    blend.add_argument("--effects", type=Path)
    blend.set_defaults(run=mix)
    args = cli.parse_args()
    if args.output.suffix.lower() != ".wav":
        cli.error("Use a new .wav output path.")
    try:
        args.run(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
