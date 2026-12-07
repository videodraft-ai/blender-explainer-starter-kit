# Editable VideoDraft example

Open [Paper Fold.vdproject](Paper%20Fold.vdproject) in VideoDraft Editor. If you downloaded a zip, extract the whole repository first. Keep the project package together with any files it contains. The example uses four picture clips, one 12-second Foley stem and four editable text callouts. The shot media and Foley are also available separately in [media](../media/).

## Rebuild the timeline

- Project format is 1080 × 1920 at 30 fps. The picture edit has hard cuts, with the same uninterrupted opening action across the four views.
- The editor uses zero-based frame positions. Its frame 0 is Blender frame 1. Place the four clips at frames 0, 84, 188, and 279, with lengths of 84, 104, 91, and 81 frames. Place the 360-frame Foley at frame 0.
- Use the phrases from [lesson.srt](../lesson.srt) with the [neutral caption preset](../../../templates/caption-look.json). The example uses warm-white semibold type, a charcoal edge, and a soft shadow. Its line breaks are in the recipe.
- An agent can import the listed files, then replace the asset-ID placeholders in [recipe.json](recipe.json) with the editor's ready library handles. Send the result through the current v2 editor API and check the response and output. The context and request ID should be specific to that opened project.
