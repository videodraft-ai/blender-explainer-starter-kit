# Render and keep the color consistent

## Set the scene and prove three frames

Use the demo's SDR starting point. Set display to **sRGB**, view transform to **AgX**, look to **Medium High Contrast**, exposure to **0**, and gamma to **1**. Set 1080 × 1920 at 30 fps. Work scene-linear inside Blender and view the display-referred result through that transform. Eevee is useful for proofs and many practical scenes. Try Cycles when accurate bounced light or translucency matters. Proof the shaders in the engine you will deliver.

Test the first, most complex contact, and last frames before rendering the sequence. Make sure linked scenes, textures, fonts and caches resolve on the target machine. Use File → External Data → Pack Resources and include any unpackable dependencies. Save the version you tested. Use numbered RGB PNG frames per shot so a range can be rerendered independently.

## Make a Rec.709 editor clip from sRGB PNG

This example applies to **opaque, 8-bit display-referred sRGB PNGs** with the Blender view already baked. It converts sRGB transfer to BT.709 transfer, encodes limited-range Y′CbCr with the BT.709 matrix, and writes the matching tags. Use a source-aware conversion for a linear EXR, HDR, alpha, or an existing video. Keep EXR originals where useful, then apply one display transform after compositing.

Use an FFmpeg build with the zscale filter, available through libzimg. Check with `ffmpeg -filters`. From the kit root:

```sh
tools/encode_srgb_shot.sh 'frames/paper_%04d.png' 1 84 shot-01.mp4
python3 tools/check_delivery.py shot-01.mp4 --frames 84
```

1. Select a render still with blacks, midtones, bright details and saturated accents. Import the converted shot into your editor. Export a short section with grades disabled. Compare the same frame in the source still, import, and export using color-managed display.
2. A systematic jump in lifted or crushed blacks, changing midtones or shifted saturation merits a range and transfer check. To compare measured patches, convert the decoded video back to sRGB first. sRGB and BT.709 store different code values for the same display-light reference, and chroma subsampling changes some edges.
3. Inspect transfer, primaries, matrix and range separately. Correct metadata is necessary and pixels also need the right conversion. Check mixed-source clips individually. Run the delivery checker on the actual export.

Use H.264, yuv420p, 30 fps and limited BT.709 as this starter's SDR delivery. Keep a higher-bit-depth master if your finishing pipeline benefits from it. Agree on any alternate aspect ratio, rate or delivery spec before shooting. [Blender displays and views](https://docs.blender.org/manual/en/5.2/render/color_management/displays_views.html) · [FFmpeg zscale filter](https://ffmpeg.org/ffmpeg-filters.html#zscale)

For a tagged 10-bit SDR editor input, use the [input transcode](tools.md#transcode-an-editor-input) before importing. It dithers to 8-bit and writes limited BT.709 output. Use a source-aware color workflow for an HDR, log, or incorrectly tagged input.
