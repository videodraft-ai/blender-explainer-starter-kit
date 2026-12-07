# Get started on a Mac

Start by asking for a video idea or by opening the included example. Install Blender and the local render tools when you are ready to make your own picture.

## 1. Open the kit in VideoDraft

1. On an Apple silicon Mac with macOS 15 or later, download VideoDraft, move it to Applications, and sign in. VideoDraft Editor ships with the app. In **Settings → Providers**, connect an agent you use or choose VD Code. [Download VideoDraft and install ADE](https://videodraft.ai/docs/getting-started?mode=film)
2. In the sidebar, click the folder icon beside **Projects** and choose **Clone GitHub repo…**. Paste the repository URL below. If you already copied it to your Mac, choose **Open folder…** and select the folder that contains the kit's README. [Projects and tasks](https://videodraft.ai/docs/projects-and-workspaces)

   ```text
   https://github.com/videodraft-ai/blender-explainer-starter-kit
   ```

3. Choose **VideoDraft mode** and start a new chat in that project. Ask **“What video should I make?”** The agent should offer ideas based on the kit. If it asks for general context or misses the repository, use the explicit prompt below.

```text
Read AGENTS.md and use the Blender Explainer skill in this repository.
What video should I make? Pitch three original 3D explainers. For each,
give me the opening action and payoff. Recommend one.
```

Pick a pitch and ask for a brief and motion proof. Give the agent your topic, audience, or assets when you have them. The included guide works when you bring a ready idea, too. [Working with agents](agent-setup.md)

### Clone from Terminal or download a copy

With Git installed, run:

```sh
git clone https://github.com/videodraft-ai/blender-explainer-starter-kit.git
cd blender-explainer-starter-kit
```

To use a copy without Git, choose **Code → Download ZIP** on the repository page and extract the archive. Open the extracted folder in ADE or your agent. Keep the entire folder together so the example and the skill can find their files.

## 2. Try the included video and edit

- Play [Paper Fold](../examples/paper-fold/media/paper-fold.mp4) to see the look and timing. It is a 12-second original example with paper Foley and callouts. An optional narration script is in the [beat sheet](../examples/paper-fold/README.md).
- From ADE's **Editor** tab, open or link the example project. You can also open the collected package in VideoDraft Editor from Finder. Keep the package intact. It contains the four picture clips and Foley needed to reopen the timeline. [Paper Fold editor project](../examples/paper-fold/editor/Paper%20Fold.vdproject)
- In Blender, open [paper-fold.blend](../blender/paper-fold.blend) and scrub across the camera markers. Duplicate the scene before making changes. You can also open the [workshop character rig](../blender/workshop-character.blend), select the rig, and try the sample poses.

## 3. Install the tools for local rendering

| Tool | Use it for |
| --- | --- |
| Blender 5.2 LTS | Open, pose, relight and render the supplied scenes. Choose a stable `macos-arm64.dmg` from the 5.2 series for Apple silicon. [Blender 5.2 LTS downloads](https://download.blender.org/release/Blender5.2/) |
| Python 3 | Run the delivery checker and Foley generator. [Python downloads](https://www.python.org/downloads/macos/) |
| FFmpeg and ffprobe | Encode the opaque sRGB frame sequence and check the SDR clip. Use an FFmpeg build with the `zscale` filter and the `libx264` encoder. [FFmpeg download options](https://ffmpeg.org/download.html) |

On a Mac with Homebrew, `brew install ffmpeg-full` supplies the needed FFmpeg tools. In the terminal used for these commands, put the full build on PATH as shown below. An existing FFmpeg installation is fine if both checks succeed. [Homebrew ffmpeg-full](https://formulae.brew.sh/formula/ffmpeg-full)

```sh
export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"
ffmpeg -hide_banner -filters | grep zscale
ffmpeg -hide_banner -encoders | grep libx264
python3 --version
```

Leave out the PATH command when using an already configured FFmpeg build. If ADE can't see an installed executable, tell the agent its path or show it the checks above.

### Render and check one frame

Run from the repository root. Blender is installed in Applications in this example. Use a fresh output folder if you run it again.

```sh
mkdir -p work/first-test
"/Applications/Blender.app/Contents/MacOS/Blender" -b blender/paper-fold.blend \
  -o //../work/first-test/paper_ -f 1
tools/encode_srgb_shot.sh 'work/first-test/paper_%04d.png' 1 1 work/first-test/paper.mp4
python3 tools/check_delivery.py work/first-test/paper.mp4 --frames 1
```

Play the new clip and compare it to the original still. Use the [color and render guide](color-and-render.md) when you are ready to render and import a complete shot.

## 4. Make your first video

1. Ask your agent to fill in the [brief](../templates/brief.md) and [shot list](../templates/shots.csv) for your idea. Approve the opening and ending before requesting a full render.
2. Ask for a low-cost Blender proof in motion. Once it reads clearly, render the final shots and cut them in the [VideoDraft Editor workflow](videodraft.md) or the editor you prefer.
3. Ask for the verified export, editable scene, and collected timeline. Review the result using the [review sheet](../templates/review.md).

The local sample needs no media generation. Cloud rendering, AI assets, or voice generation are optional. Use your own account and check estimates before running them. [VideoDraft accounts and usage](https://videodraft.ai/docs/providers-and-usage)
