# Paper Fold

An original 12-second visual explainer about a simple two-panel pop-up spread. Four cameras follow the same continuous page and panel motion. Instructional text and Foley demonstrate the cut. The script below is timing guidance for an optional original voice.

[Finished cut](media/paper-fold.mp4) · [Blender scene](../../blender/paper-fold.blend) · [Shot plan](shots.csv) · [SRT](lesson.srt) · [Editor handoff](editor/README.md)

| Time | Callout | Picture and optional script |
| --- | --- | --- |
| 0.0–2.8 s | How does a pop-up book rise? | Start with the book opening. “As this pop-up book opens, a fold rises from the page.” |
| 2.8–6.27 s | The pages pull two glued tabs | Push in to the ochre attachment at each side. “Each page carries a tab, and those tabs pull the two panels apart.” |
| 6.27–9.3 s | The joined fold stands up | Cut to the side and show the spine, spread and ridge together. “The panels stay joined at the crease, so they form a tent above the spread.” |
| 9.3–12.0 s | Flat paper becomes a 3D shape | Reveal the open spread so the starting question reads as a result. “Open the book and the same sheet becomes a shape you can reach around.” |

## How the model connects

Two pages turn symmetrically about the spine. Each holds a glued tab at the same distance from the center. Two equal-length paper panels share a ridge and pivot on those tabs. As the book opens, the tabs move outward, the panels unfold and the ridge sits above the open spread. The animation is idealized rigid cardstock geometry with small bevels. It covers the illustrative opening range between 32 and 179 degrees.

The Blender geometry check measures both panel endpoints at all 360 frames. It allows a separate visual review for shading, apparent contact and camera motion. To change the dimensions, edit the build script, regenerate the mesh and keyframes, then rerun the check.

## Reproduce a proof

Commands are run from the repository root. Replace `blender` with your Blender executable if it is outside PATH. Use an empty output folder for each run.

```sh
mkdir -p work/proof
blender -b blender/paper-fold.blend --python-exit-code 1 --python tools/check_fold.py
blender -b blender/paper-fold.blend -o //../work/proof/paper_ -f 1,110,205,315
tools/encode_srgb_shot.sh 'work/proof/paper_%04d.png' 1 1 work/proof/first-frame.mp4
python3 tools/check_delivery.py work/proof/first-frame.mp4 --frames 1
```

Render the whole source with `blender -b blender/paper-fold.blend -o //../work/proof/paper_ -a`. Encode frame ranges 1–84, 85–188, 189–279 and 280–360 as separate shots. Rebuild the scene or character with `blender -b --python blender/build_book.py -- work/paper-fold.blend` or `blender -b --python blender/build_character.py -- work/workshop-character.blend`. Generate the Foley with `python3 tools/make_paper_foley.py work/paper-foley.wav`.
