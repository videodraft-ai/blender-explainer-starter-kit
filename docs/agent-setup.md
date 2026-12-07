# Use with an agent

Open the cloned folder as the workspace and start a chat. Codex discovers [AGENTS.md](../AGENTS.md), and Claude Code imports it through [CLAUDE.md](../CLAUDE.md). [Codex project instructions](https://developers.openai.com/codex/guides/agents-md) · [Claude Code project instructions](https://code.claude.com/docs/en/memory)

If you use a different agent, paste this in the cloned workspace.

```text
Read skills/blender-explainer/SKILL.md from this repository.
Use it to plan an original 3D explainer for [topic and audience].
Ask me before paid generation and keep the Blender source editable.
```

Share your footage or model rights, your preference for Blender-only picture or optional AI video, budget, and chosen editor when you have them. For installation and the first render, follow [Get started on a Mac](getting-started.md).

## Notes for agents

1. Enter at the user's requested stage. The look is the user's choice; offer the [starting look](style.md) only when they have none. Pitch only when asked for ideas. If a production brief arrives without a topic, ask for the subject and wait.
2. Use the user's project or a fresh work folder. Keep the sample available as a reference. Log source facts, asset rights, cut timings, and how to rebuild the edit.
3. In ADE, use the bundled VideoDraft skill for current tools, credit checks, and native timeline work. For the included SDR delivery scripts, verify FFmpeg provides `zscale` and `libx264`. [VideoDraft project skills](https://videodraft.ai/docs/prompt-library)
4. From another workspace, link the checkout in ADE or give the agent the path to the skill in this repository so its guides and templates resolve.
5. Keep one video per chat so its decisions stay together. Record the budget and approvals in the [brief](../templates/brief.md), and wait for direction after showing a version. [Production workflow](production.md)
