# Run a production

Ask the user which checkpoints they want to see before paid work. At least show the plan and a short motion proof before an expensive final render. Keep decisions and file versions in the [brief](../templates/brief.md). A new cost, scope change or factual claim can reopen a decision.

## Control costs

Estimate and state the cost before any paid generation, render or finishing request, and stay within the budget the user sets. Ask before going over it. After an interruption, check whether a job already exists before starting it again.

For AI video, compare low-cost drafts in motion before paying for a final when the model supports it. If it doesn't, use a short approved proof and estimate the final separately.

## Render in the cloud

1. Pack resources and preserve paths. Test a few frames first to check the render engine, color, dependencies and time per frame, then check representative frames across the shot.
2. Estimate the full render from the test. Split long renders into smaller jobs when the service supports it, but not across a simulation that needs earlier frames.
3. Check each downloaded range against what you submitted, including frame counts, before joining.
4. Stop idle machines once outputs are saved. [VideoDraft CLI repository](https://github.com/videodraft-ai/cli)
