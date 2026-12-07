"""Check SDR frame count, BT.709 tags, decode, and optional production QC."""
import argparse
from fractions import Fraction
from pathlib import Path
import platform
import subprocess

from _media import analyze, event_ranges, finite_number, finite_seconds, loudness, probe, voice_gaps


def interval(value):
    try:
        start, end = map(finite_seconds, value.split(":"))
        if start < end:
            return start, end
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use START:END in seconds, with START before END.")


def picture_errors(args, streams):
    pictures = [stream for stream in streams if stream["codec_type"] == "video"]
    if len(pictures) != 1:
        return [f"expected one video stream, got {len(pictures)}"]
    picture = pictures[0]
    expected = {
        "codec_name": "h264",
        "pix_fmt": "yuv420p",
        "color_space": "bt709",
        "color_primaries": "bt709",
        "color_transfer": "bt709",
        "color_range": "tv",
        "width": args.width,
        "height": args.height,
        "nb_read_frames": str(args.frames),
    }
    errors = [
        f"{key} expected {value}, got {picture.get(key)}"
        for key, value in expected.items()
        if picture.get(key) != value
    ]
    if Fraction(picture["avg_frame_rate"]) != args.fps:
        errors.append(f"expected {args.fps} fps, got {picture['avg_frame_rate']}")
    if args.audio or args.target_lufs is not None or args.max_true_peak is not None:
        if not any(stream["codec_type"] == "audio" for stream in streams):
            errors.append("missing audio stream")
    return errors


def decode(args):
    command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror"]
    if args.hardware_decode:
        if platform.system() != "Darwin":
            raise ValueError("VideoToolbox hardware decode requires macOS.")
        # Require VideoToolbox frames so a software fallback cannot pass.
        command += ["-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld"]
    command += ["-i", str(args.path)]
    if args.hardware_decode:
        command += ["-map", "0:v:0", "-vf", "hwdownload,format=nv12", "-an"]
    subprocess.run([*command, "-f", "null", "-"], check=True)
    print("Apple VideoToolbox hardware decode passed." if args.hardware_decode else "Decode passed.")


def review_sound(args, errors):
    if args.target_lufs is not None or args.max_true_peak is not None:
        integrated, peak = loudness(args.path)
        print(f"Mix: {integrated:.1f} LUFS integrated, {peak:.1f} dBTP.")
        if args.target_lufs is not None and abs(integrated - args.target_lufs) > args.lufs_tolerance:
            errors.append(f"mix loudness outside {args.target_lufs} ± {args.lufs_tolerance} LUFS")
        if args.max_true_peak is not None and peak > args.max_true_peak:
            errors.append(f"true peak exceeds {args.max_true_peak} dBTP")
    if args.voice_stem and args.min_voice_gap is not None:
        _, gaps = voice_gaps(args.voice_stem, args.min_voice_gap)
        errors.extend(f"dry voice gap {start:.3f}–{end:.3f}s" for start, end in gaps)
        if not gaps:
            print(f"No internal dry voice gaps at or above {args.min_voice_gap}s.")


def review_stills(args, errors):
    duration = float(args.frames / args.fps)
    log = analyze(args.path, "-map", "0:v:0", "-an", "-vf",
                  f"freezedetect=n=-50dB:d={args.still_seconds}")
    for start, end in event_ranges(log, "freeze", duration):
        approved = any(a - 0.001 <= start and end <= b + 0.001 for a, b in args.allow_still)
        if not approved:
            errors.append(f"unreviewed still stretch {start:.3f}–{end:.3f}s")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path", type=Path)
    cli.add_argument("--frames", type=int, required=True)
    cli.add_argument("--fps", type=Fraction, default=Fraction(30))
    cli.add_argument("--width", type=int, default=1080)
    cli.add_argument("--height", type=int, default=1920)
    cli.add_argument("--audio", action="store_true", help="Require an audio stream.")
    decoding = cli.add_mutually_exclusive_group()
    decoding.add_argument("--hardware-decode", action="store_true", help="Require Apple VideoToolbox decode.")
    decoding.add_argument("--skip-decode", action="store_true", help="Run metadata and requested analysis only.")
    cli.add_argument("--target-lufs", type=finite_number, help="Expected integrated mix loudness in LUFS.")
    cli.add_argument("--lufs-tolerance", type=finite_seconds, default=2, help="Allowed deviation in LUFS.")
    cli.add_argument("--max-true-peak", type=finite_number, help="Maximum mix true peak in dBTP.")
    cli.add_argument("--voice-stem", type=Path, help="Dry recorded speech for the internal gap check.")
    cli.add_argument(
        "--min-voice-gap",
        type=finite_seconds,
        help="Flag internal pauses in --voice-stem at or above this many seconds. Your pacing choice; no default.",
    )
    cli.add_argument("--scan-stills", action="store_true", help="Flag unreviewed near-static stretches.")
    cli.add_argument("--still-seconds", type=finite_seconds, default=0.5)
    cli.add_argument("--allow-still", type=interval, action="append", default=[], metavar="START:END")
    args = cli.parse_args()
    if min(args.frames, args.width, args.height, args.fps, args.still_seconds) <= 0 or (
        args.min_voice_gap is not None and args.min_voice_gap <= 0
    ):
        cli.error("Frame count, dimensions, frame rate and minimum durations must be positive.")
    try:
        errors = picture_errors(args, probe(args.path, count_frames=True)["streams"])
        if not errors and not args.skip_decode:
            decode(args)
        review_sound(args, errors)
        if args.scan_stills:
            review_stills(args, errors)
        if errors:
            raise ValueError("; ".join(errors))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f"{args.path}: {error}\n")
    print(f"{args.path}: {args.width}×{args.height}, {args.frames} frames at {args.fps} fps, limited BT.709 H.264")


if __name__ == "__main__":
    main()
