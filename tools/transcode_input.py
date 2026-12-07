"""Convert tagged SDR BT.709 footage, including 10-bit video, for the editor."""
import argparse
from pathlib import Path
import subprocess

from _media import probe


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path, help="New MP4 output path.")
    args = cli.parse_args()

    try:
        streams = probe(args.source)["streams"]
        video = next((row for row in streams if row["codec_type"] == "video"), {})
        tags = ("color_space", "color_primaries", "color_transfer")
        range_name = {"tv": "limited", "pc": "full"}.get(video.get("color_range"))
        if not range_name or any(video.get(tag) != "bt709" for tag in tags):
            raise ValueError("Expected known SDR BT.709 input tags and range. Resolve its source color first.")
        conversion = (
            "zscale=matrixin=709:primariesin=709:transferin=709:"
            f"rangein={range_name}:matrix=709:primaries=709:transfer=709:"
            "range=limited:dither=error_diffusion,format=yuv420p"
        )
        subprocess.run(
            ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-n",
             "-i", str(args.source), "-map", "0:v:0", "-map", "0:a:0?", "-vf", conversion,
             "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-color_range", "tv",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-ar", "48000", "-movflags", "+faststart", str(args.output)],
            check=True,
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
