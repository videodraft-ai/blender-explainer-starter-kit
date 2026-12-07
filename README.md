# Blender Explainer Starter Kit

Make original vertical 3D explainers with Blender and VideoDraft. Use the kit to turn a question, a story or a physical process into a short animated explanation viewers can follow on a phone.

[Download VideoDraft for Mac](https://videodraft.ai/docs/getting-started?mode=film) · [Mac setup guide](docs/getting-started.md)

## Quick start

In VideoDraft for Mac, click the folder icon beside **Projects**, choose **Clone GitHub repo…**, and paste the repository URL.

```text
https://github.com/videodraft-ai/blender-explainer-starter-kit
```

To clone from Terminal, run this and open the folder in your agent.

```sh
git clone https://github.com/videodraft-ai/blender-explainer-starter-kit.git
cd blender-explainer-starter-kit
```

Start a chat in the cloned workspace. **“What video should I make?”** is enough when the agent loads the project instructions. You can also paste this prompt to point the agent at the kit.

```text
Read AGENTS.md and use the Blender Explainer skill in this repository.
What video should I make? Pitch a few original 3D explainers for my
audience. For each, give me the opening, the payoff, why people would
care, a source for the key fact, and the main Blender challenge.
Wait for my choice.
```

## Turn an idea into a video

Once you have a topic, replace the bracketed text and paste this into the same chat.

```text
I want to make a short 3D explainer about [topic or chosen pitch].
My look: [your style, brand or references, or ask me]. Use the kit's
brief template. Draft a sourced script and shot list, and identify the
models the story depends on. Show me the plan and a motion proof
before the full render. State costs before any paid work and stay
within the budget I set.
```

After you approve the motion proof, ask for the full render and edit. Paste this checklist when you have a cut to review.

```text
Review my exported video against this checklist. Give timestamps for
anything that needs attention.
- It follows the approved script and look, and every fact matches
  its source.
- Models, contact, shadows, and camera motion hold up in motion.
- Captions match the voice, and the mix is clear at phone volume.
- The export has the intended color, frame count, and no decode errors.
- The editable Blender scene and collected timeline open with their media.
```

## Open the example

**Paper Fold** is a 12-second explainer about how a pop-up book opens. The included scenes, source clips, and timeline let you follow one mechanism from Blender to the edit.

[![Four shots from the Paper Fold example](examples/paper-fold/media/shot-guide.jpg)](examples/paper-fold/README.md)

[Watch the cut](examples/paper-fold/media/paper-fold.mp4) · [Blender scene](blender/paper-fold.blend) · [Editable VideoDraft project](examples/paper-fold/editor/Paper%20Fold.vdproject) · [Character rig](blender/workshop-character.blend)

## Guides and templates

- **Story and look** · [Style, cameras, lighting, and captions](docs/style.md)
- **Research and plan** · [Fact-check sheet](templates/fact-check.md) · [Brief](templates/brief.md)
- **Build and render** · [Production workflow](docs/production.md) · [Blender workflow](docs/blender.md) · [Color and render](docs/color-and-render.md)
- **Edit and deliver** · [VideoDraft workflow](docs/videodraft.md) · [Local tools](docs/tools.md) · [Review sheet](templates/review.md)
- **Work with an agent** · [Agent setup](docs/agent-setup.md) · [Lessons](docs/lessons.md) · [Troubleshooting](docs/troubleshooting.md)
- **Prepare a release** · [Posting copy](templates/posting.md)

## About VideoDraft

VideoDraft is the Mac workspace we use to plan with agents, manage media, and finish the edit. [videodraft.ai](https://videodraft.ai/) · [Asset credits and sharing terms](ASSETS.md)

The kit is available under the [MIT License](LICENSE).
