# Local production tools

Run from the kit root. The tools use Python 3 and FFmpeg with ffprobe. The transcode needs `zscale` and `libx264`. Apple hardware decode needs a Mac and an FFmpeg build with VideoToolbox. Use new paths for outputs so your approved files stay available. [Setup](getting-started.md)

## Check a delivery and its source clips

The basic check requires an 8-bit H.264 clip tagged with limited range and BT.709 matrix, transfer and primaries. It checks dimensions, frame count and frame rate, then decodes the clip. Use `--width`, `--height` and `--fps` for a different SDR edit.

```sh
python3 tools/check_delivery.py media/shot-01.mp4 --frames 84
```

For a narrated export, use the dry voice stem, a project loudness target, and a full mix. The baseline below uses ±2 LUFS tolerance. On a Mac, require VideoToolbox hardware frames to catch playback failures that software decode can miss.

```sh
python3 tools/check_delivery.py media/final.mp4 --frames 360 --audio \
  --hardware-decode --target-lufs -16 --max-true-peak -1 \
  --voice-stem media/voice.wav --min-voice-gap 0.6 --scan-stills
```

Review each reported still stretch. If the hold is intentional, record its time range in the [review sheet](../templates/review.md) and pass `--allow-still START:END`. With `--voice-stem`, pass `--min-voice-gap` with the longest pause your pacing allows; the check flags longer internal pauses in the dry narration. Leave speech checks out of a dialogue-free piece. Verify color against a known frame, since tags describe the pixels but cannot repair them.

## Transcode an editor input

For a generated clip whose signal and tags are known SDR BT.709, convert 10-bit picture to 8-bit limited-range H.264 before importing into the editor. Preserve the source. The tool refuses untagged, HDR, and alternate color spaces so you can resolve their color separately. Compare frame counts, color and playback after conversion. [Color guide](color-and-render.md)

```sh
python3 tools/transcode_input.py media/generated.mov media/editor-clip.mp4
```

## Prepare narration and mix

Work from a clean dry stem. If you want tighter pacing, shorten pauses longer than your chosen `--minimum` before alignment so the caption times match the final voice. Listen to each edited pause for breaths or cut words. The first command prints the removed ranges in source time. Mastering uses a high-pass and two-pass loudness normalization. Mix expects the music and effects to start at zero with any needed silence already in each stem. It uses speech-keyed compression on the beds and a peak guard on the mix.

```sh
python3 tools/audio.py tighten media/voice-raw.wav media/voice-tight.wav --minimum 0.6
python3 tools/audio.py master media/voice-tight.wav media/voice.wav
python3 tools/audio.py mix media/voice.wav media/mix.wav \
  --music media/music.wav --effects media/effects.wav
```

Verify the final mix after encoding, including loudness, true peak, and intelligibility on a phone.

## Snap captions to speech

Export timecoded words from an aligner or transcriber against the final dry voice. The tool checks script tokens against the timed words and starts each short cue at the first spoken onset. Fix mismatches in the script or alignment before continuing. Give the script natural line breaks. This tool needs no model download.

```json
{
  "words": [
    {"word": "The", "start": 0.08, "end": 0.19},
    {"word": "pages", "start": 0.20, "end": 0.48},
    {"word": "open", "start": 0.49, "end": 0.76}
  ]
}
```

Optionally pass a layout file. Use normalized top-left `x, y, width, height` face boxes over the final video's time ranges. The tool will move an overlapping cue to another slot. For captions with a bright area behind them, specify the affected range and slot to apply shade there. Review shots where a cue moves or the background changes mid-phrase.

```json
{
  "faces": [{"start": 0.0, "end": 0.4, "box": [0.38, 0.7, 0.24, 0.26]}],
  "bright": [{"start": 0.4, "end": 1.0, "center_y": 0.8}]
}
```

```sh
python3 tools/captions.py work/script.txt work/words.json work/voice-captions \
  --fps 30 --layout work/caption-layout.json
```

The outputs are SRT timing, ASS with placement and local shade, and JSON with frame ranges and layout decisions. SRT carries words and times. In a native editor, place it and apply the JSON cues as layout decisions using the [caption preset](../templates/caption-look.json). Set a small charcoal backdrop for flagged cues. Check the exported frame at phone size. Specify an installed font with `--font` when using ASS.

## Make an original cover

Choose an original frame or render an angle for the cover. Keep the main silhouette and any short title readable in a center crop. Use original art for the poster and previews. Film frames and cast photos belong in the research material.

```sh
python3 tools/cover.py media/original-render.mp4 media/cover \
  --at 1.4 --confirm-original
```

This writes a vertical PNG, a small vertical preview, and a square preview. To add a short, centered title, pass `--title` and `--font` with a permitted local font file. Check the real crop for each publishing surface.

## Keep Git focused on production notes and source

In a production checkout, optionally install the staged-file check. If you already use hooks, integrate the script with your existing hook.

```sh
git config --get core.hooksPath
git config --local core.hooksPath hooks
```

The hook reads the Git index. It blocks staged media and files over 1 MB. Keep generated assets and caches in project storage and record their paths in the [brief](../templates/brief.md). The included example is already tracked.
