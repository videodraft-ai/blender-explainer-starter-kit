# Troubleshoot a motion proof

| Symptom | First check | Repair and verify |
| --- | --- | --- |
| Crawling fringe on a moving person | Step the same hand or hair edge through three adjacent frames. Check whether a matte moves independently of its background | Use a skinned 3D subject in the set for camera travel and contact. For necessary alpha, check straight versus premultiplied interpretation, motion blur, and edge coverage when you composite |
| Mannequin-like acting | Watch in silhouette. Does the actor look toward the cause and change weight when making contact? | Add anticipation, held contacts and an uneven recovery. A hand close-up needs separate finger poses and actual grip geometry |
| A model looks like the wrong variant | Compare its silhouette and distinguishing features with an approved reference under matched perspective | Repair the base mesh and check again in the delivery cameras. Retain reference views and the approved rig |
| Face or costume changes at a cut | Compare the last and first frames under matched light. Check hair, pose, gaze, clothing and prop position | Use one continuity asset or constrain a short AI finish to the approved render. Reject a take with unstable features |
| Body feels like a slideshow | Play the middle without narration. Count visible changes caused by something in the scene | Animate the action itself, with an active subject and stages of change. Shorten camera moves that reveal no new information |
| Props or hands float | Inspect the evaluated render rig and shadow from a side camera | Establish a contact target, hold it through the action and check any constraints or switches at subframes if you use motion blur |
| Color looks darker after import | Compare the exact same frame before and after export. Inspect range, transfer and matrix | Verify input interpretation and actual pixel conversion with the [color guide](color-and-render.md). A color tag edit alone cannot repair an erroneous conversion |
| Black, magenta, or wrong texture in cloud output | Inspect source dependencies, linked libraries and bundled fonts | Pack resources and rerender at least an early, middle and late frame on the destination |
| Lost or duplicated frames | Compare source lengths and in/out points at the timeline rate | Check the sequence numbering and editor timebase first. Render or reencode just the affected range |
| Caption sits across the action | Watch at phone scale and compare the busy shots around the caption | Move the individual phrase away from the person or linkage. Validate the final font, words and onset in the export |
| Voice sounds broken | Listen to the dry read, then the actual edit with sound | Fix malformed words with a read or take change. Tighten dead gaps and lower competing music or Foley |
Use the [local tools](tools.md) to check files and the [final review sheet](../templates/review.md) to record what blocked delivery and what was rechecked.
