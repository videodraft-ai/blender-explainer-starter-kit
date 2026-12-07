# Build and animate in Blender

## Reuse the starter assets

Open [paper-fold.blend](../blender/paper-fold.blend). Use File → Append → Collection to bring a reusable collection into your own project. To preserve the camera markers and lighting together, open the supplied scene and Save As before making changes.

- **Editable book and linkage** contains sheet hinges, bookcloth boards, two folding panels, glued tabs, printed rules, and the ridge. [build_book.py](../blender/build_book.py) rebuilds it from its dimensions and angle curve. Changes to linkage dimensions require a matching animation update.
- **Tabletop and props** contains the cyclorama, modelled cards, a weight, and pencil. The props have material assignments and editable object geometry.
- **Cameras and studio lights** contains four keyed cameras and three area lights. Scrub the marked camera moves and see how lens and distance work together.
- **Workshop Character** in [workshop-character.blend](../blender/workshop-character.blend) is an original stylized blocking figure. Append the matching collection, then select Workshop Rig in Pose Mode and rotate named bones. The starter has solid meshes with rigid skin weights and a keyed gesture. Use a deforming production mesh for a realistic hero face, articulated fingers, and close clothing.

[Workshop figure in neutral and posed views](../blender/character-poses.jpg)

## Prepare your own model

1. Identify the model, variant, scale and shot angles. Gather front, side and three-quarter references. Record distinguishing parts and sources in the [asset register](../templates/assets.csv).
2. Give a hero asset a proportionally sound base. Image-to-3D can produce starter geometry from clean views of the same subject. Inspect the back, underside, topology and actual materials before choosing it.
3. Apply scale before binding, correct normals, remove hidden junk, and set origins at hinge, axle and grip points. Use sRGB for base color and Non-Color for roughness, metal, masks and normal maps. Check seams and texture scale under the shot lights.
4. Test shoulders, elbows, fingers, hips and knees at motion extremes. Repair weights at each collapsed joint. Inspect expressions, and give fabric and hair their own material response. Bake simulations or include the caches that must repeat.
5. For people with depth, animation and contact, start from skinned 3D meshes. Transparent mattes can develop crawling edges, incorrect overlap and sliding perspective when you move the person or camera. Preview contacts and shadows on the character and environment in the same rendered scene.

Use native Blender collections for Blender rigs, GLB for portable meshes and materials, or FBX for suitable skinned assets and motion libraries. Check import axes, size, missing materials, rest pose and rig fps. Keep the source and record which rights cover publishing a render and which cover redistributing the mesh.

## Proof the motion

Block the full cause and effect on a simple stage with delivery cameras. Use targets or constraints for planted feet and held objects. Animate the grasp and release at explicit frames and check the parent switch from both sides. Test moving geometry against the travel limits and clearances of each part.

Watch in silhouette and from a side view. Compare poses across cuts. Step through hands, feet, labels, mechanism motion, occlusion and any area that flickers. A contact sheet helps locate a problem. Confirm it in consecutive frames and at speed. Use the [review sheet](../templates/review.md).

## Use AI where it helps

Keep generated references consistent across clothing, props, lighting and angles. Clean, rig and light still or mesh assets in Blender. If choosing AI video, start with a short proof based on your own approved render and action. Inspect continuity of faces, hands, motion, shadows and model identity. Keep a Blender alternative and record the technique per shot. The kit demo uses native Blender for all picture.

## Add a higher-detail skinned human

For a proportion study or a prepared skeleton, a public rig library such as Microsoft Rocketbox is one starting point. Its upstream project publishes rigged avatars under MIT terms. Choose the character and quality level that suit the camera, verify the specific files and license you use, and keep the notice if carrying the assets forward. [Rocketbox mesh library](https://github.com/microsoft/Microsoft-Rocketbox) · [Upstream license](https://github.com/microsoft/Microsoft-Rocketbox/blob/master/LICENSE.md)

Import one FBX and its matching textures into a clean Blender scene. Compare a neutral pose with an extreme pose in the actual shot camera. Pick the position where a face, wrist or ankle matters most. Check lip shape and eye direction, elbow and knee volume, and the fabric over the joint. Use an IK target for planted limbs and a pole target to direct the flex. Verify the final evaluated mesh in render. The kit ships its own stylized practice skeleton and documents how to swap in a detailed production model.

## Model accuracy and shot routing

Before animation, compare each hero model with reference photos or authorized frames from the relevant views. Confirm identity, variant, outline, scale, colors, and mechanically important details. Record matched and missing features in the [asset register](../templates/assets.csv).

Use the [shot list](../templates/shots.csv) to choose each shot's picture source.

| Route | When it earns the shot | Proof before final |
| --- | --- | --- |
| Blender | The viewer must see geometry, motion, cause, or a change of state | Check variant, contact, simulated state and camera in motion |
| AI | A brief illustrative finish adds expression or atmosphere | Match the accepted Blender view and motion from a low-resolution take |
| Footage | A necessary observed moment needs the original frame as evidence | Check official source, rights, timecode, and label |
