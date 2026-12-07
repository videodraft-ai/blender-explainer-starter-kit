# VideoDraft from assets through editable export

The example works with Blender and any editor. Use your own sign-in, permissions and billing for VideoDraft cloud tools. Check current model availability and price before starting a paid job. [VideoDraft documentation](https://videodraft.ai/docs/overview)

To install the Mac app and open the kit for the first time, follow [Get started on a Mac](getting-started.md).

## Make or source assets

- In AI Studio, choose an image, video or sound model. For consistency, use the same clean reference for related characters and wardrobe. You can source an original model separately or use image-to-3D. Download mesh and textures, confirm the geometry in Blender, and rig it locally or use supported rigging. Log asset source, license and changes. [AI Studio basics](https://videodraft.ai/docs/web-ai-studio)
- The CLI and MCP let you estimate and generate repeatably from an agent. In ADE, use the bundled CLI with the app's skill instructions. For other setups, follow the public install and sign-in instructions. Use a secret store for unattended access. Keep every paid job's ID and check its status after a timeout. [Command line guide](https://videodraft.ai/docs/cli)
- Record or generate original narration, effects and music as separate tracks. Confirm that the voice and the sounds can be used in your intended output. Mix around the speech and store the dry read.
- For supported AI video models, estimate a low-resolution draft and review it in motion. Approve one take for finalization and check the final against that draft. Preserve the selected job ID with the shot.

## Render a Blender scene

Render locally for quick tests. With VideoDraft Cloud Render, pack dependencies and check the live prices. Test a few frames first. Split long finals into smaller jobs when practical, check their ranges, then stop idle machines after saving the outputs. [Production workflow](production.md#render-in-the-cloud) · [VideoDraft CLI](https://videodraft.ai/docs/cli)

## Cut on the Mac

1. Open VideoDraft Editor from ADE. Choose File → New Project and set 9:16, 1080p and 30 fps. Check the input color tags and transcode tagged SDR 10-bit AI clips to 8-bit before import. Add the shot clips, dry narration if used, Foley and music. Wait for the files to finish loading. [Local tools](tools.md#transcode-an-editor-input)
2. Put the voice on its own track. Place shot ranges from the beat sheet. Sequence physical action against the words. Lay effects at actual contacts and keep them clear of speech.
3. Create captions from final audio or import an SRT, verify words and timing, then apply the [caption values](style.md#narration-and-text). Inspect the actual exported frame for placement and fallback fonts.
4. Choose File → Export, Video, H.264 and 1080p. Watch the export with sound, compare its color, and run the [review sheet](../templates/review.md). Export the collected VideoDraft project and open it independently to verify the media. For an NLE exchange, include a matching MP4 because text and effect support varies. [Native editor walkthrough](https://videodraft.ai/docs/editor-walkthrough) · [Editor reference](https://videodraft.ai/docs/native-editor)

## Cut with an agent

Use the installed editor's live tools. Create/open with `project_manage` and import with `library_manage`. Use the ready media IDs and actual editor frame durations. Apply a single `edit_apply` recipe for the picture, audio and text. Submit video and collected project exports using `delivery_manage`. Poll the submitted jobs, decode the resulting MP4 and reopen the collected project. The native editor runs locally. [Example recipe](../examples/paper-fold/editor/README.md)

## Use another editor

Import the verified clips and audio into Blender's Video Sequencer or your preferred NLE. Match the example's frame rate and use its SRT and shot list as timing guides. For your own cut set the intended display transform and SDR delivery settings. Compare an actual export with the reference stills.

## Example CLI steps on a Mac with ADE

Set the app-bundled executable and use its current help. Put your own licensed views in the working folder. These examples use the current documented option names. The estimate calls are useful before deciding whether to generate anything.

```sh
VD='/Applications/VideoDraft.app/Contents/Resources/sidecar/vendor/path/videodraft'
"$VD" models 3d
"$VD" generate 3d --input-mode image --ref ./owned-front-view.png --estimate
"$VD" render prices
"$VD" render blender --help
```

Once you have priced and approved the job, use `--download ./work/mesh` with the chosen 3D model and import its GLB or FBX. Before rigging, check that Blender shows the correct scale and the generated surfaces have no holes or unwanted geometry. Keep the generation manifest in your own workspace.

For a cloud render test, use `"$VD" render blender blender/paper-fold.blend --frames 1-84 --test`. This submits a paid three-frame test and estimates the full range. Verify the rendered frames and output color before the 84-frame run. Use `--no-wait` for longer runs and keep the job receipt so you can resume or download it by ID.

For finalizable video drafts, check `"$VD" generate video --help` for `--draft` and supported models. Once a take is approved, run `"$VD" finalize-draft "$DRAFT_ID" --resolution 1080p --estimate` with its generation ID to quote the final. Use the same command without `--estimate` after the final cost is approved.
