"""Make a vertical cover and phone previews from an original SDR render."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import textwrap

from _media import finite_seconds


def image(source, output, filter_graph, *, time=0, directory=None):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-n",
         "-ss", str(time), "-i", str(source.resolve()), "-vf", filter_graph,
         "-frames:v", "1", str(output.resolve())],
        check=True, cwd=directory,
    )
    if not output.is_file() or not output.stat().st_size:
        raise ValueError(f"No frame written to {output}. Check the input timestamp.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="A display-ready original still or original video render.")
    cli.add_argument("prefix", type=Path, help="New output prefix for cover and previews.")
    cli.add_argument("--at", type=finite_seconds, default=0)
    cli.add_argument("--confirm-original", action="store_true", help="Confirm original artwork or 3D render.")
    cli.add_argument("--title", help="Optional short title. Requires --font.")
    cli.add_argument("--font", type=Path, help="Path to a permitted local font file.")
    args = cli.parse_args()
    if not args.confirm_original:
        cli.error("Use original artwork or a 3D render and pass --confirm-original.")
    if bool(args.title) != bool(args.font):
        cli.error("--title and --font are used together.")

    cover, phone, crop = [
        args.prefix.with_name(args.prefix.name + suffix)
        for suffix in (".png", "-phone.jpg", "-square.jpg")
    ]
    if any(path.exists() for path in (cover, phone, crop)):
        cli.error("Cover files already exist. Use a new prefix.")
    base = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    try:
        with tempfile.TemporaryDirectory() as directory:
            if args.title:
                lines = textwrap.wrap(args.title, width=23, break_long_words=False)
                if len(lines) > 2 or any(len(line) > 23 for line in lines):
                    raise ValueError("Shorten the title to fit two lines of 23 characters or fewer.")
                work = Path(directory)
                (work / "title.txt").write_text("\n".join(lines), encoding="utf-8")
                (work / "font").write_bytes(args.font.read_bytes())
                base += (
                    ",drawtext=fontfile=font:textfile=title.txt:expansion=none:"
                    "fontcolor=0xf8f7f2:fontsize=72:line_spacing=8:x=(w-tw)/2:y=h*0.67-th/2:"
                    "box=1:boxcolor=0x20242b@0.72:boxborderw=24"
                )
            image(args.source, cover, base, time=args.at, directory=directory)
        image(cover, phone, "scale=320:568")
        image(cover, crop, "crop=1080:1080,scale=320:320")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
