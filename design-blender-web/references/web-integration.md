# Blender assets in production web pages

## Choose the representation deliberately

A rendered still gives precise art direction with a small runtime footprint. A rendered animation gives controlled camera/shading without a live scene. A real-time model supports user-controlled views and scene response, but adds loading, GPU and interaction complexity. Hybrid pages can combine these routes. Choose per section rather than requiring every page to be a 3D canvas.

Keep content hierarchy and important interactions in HTML. The site's primary message and action must remain usable while graphics load, fail or are disabled. Design the static or reduced-motion route alongside the immersive one.

## Asset contracts

For each scene/media asset, record the source `.blend`, export revision, role, desktop/mobile composition, dimensions/duration or model bounds, delivery paths, material/animation requirements, fallback, ownership/license and verification status. Keep this in the existing design record or brief; do not create an unneeded registry for one image.

For glTF, consult the installed Blender version's [official export manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html). Export supports a defined subset of Blender's scene representation. Principled/unlit materials and supported animation channels must be checked against the actual exporter/runtime. Procedural materials, constraints, simulations, area/world lighting and color appearance must not be assumed to transfer unchanged. Bake or recreate the necessary parts and inspect the real export. Exported geometry may gain vertices through triangulation and attribute seams; measure the file/runtime result rather than relying only on viewport counts.

Verify axes, scale, pivots, transforms, normals, texture color interpretation and animation clips. Export only the intended owned content. Avoid including hidden high-resolution source meshes or unused textures merely because they exist in the scene.

## Load and maintain a real-time asset

Inspect the website's installed library versions before choosing code. Reuse an existing renderer and framework integration. Keep browser/GPU creation out of server-only execution and ensure hydration does not replace meaningful content with an empty canvas.

With Three.js, [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) loads glTF assets. Draco, KTX2 and meshopt assets need their matching loader/decoder support. Register only what the export requires, verify compatible versions and serve required runtime files at working deployed URLs. Compression is not a benefit if decoder cost or failed requests erase the gain.

Own lifecycle explicitly: renderer/canvas, resize and visibility listeners, observers, frame loop, controls and asset resources. Stop/restart work with visibility appropriately, and release owned resources when the scene unmounts. Follow the renderer/framework's disposal conventions; do not dispose resources still shared by other scenes or caches. Check the [Three.js cleanup guidance](https://threejs.org/manual/en/cleanup.html) for the actual runtime implementation.

Provide a useful immediate poster/HTML presentation with reserved dimensions. Upgrade to the live scene when ready. On load failure, missing capability or context loss, retain/recover that presentation and keep the main action accessible. Track missing production assets in the development record; do not expose Blender/MCP connection diagnostics to site visitors or present a temporary placeholder as the finished visual. Verify route navigation, repeated mounts and slow/failed asset requests, not only first load.

## Motion, navigation and input

Use subtle motion to explain form, guide attention or connect sections. Do not hijack the browser scroll or require a cinematic sequence before access to the site. Keep touch scrolling natural; prevent gesture conflicts between model controls and page navigation. Provide visible semantic controls for essential actions and keyboard alternatives for required scene operations.

Respect [prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) in both CSS and the JavaScript scene/video logic, including changes while the page is open. Reduce or remove camera travel, parallax, auto-rotation and decorative looping; preserve the content and useful controls. Offer pause/control where needed. Hover is an enhancement, not the only access route.

Decorative visuals should not flood the accessibility tree. If scene interaction conveys meaningful content, provide a textual/semantic equivalent and accessible controls. Essential copy/CTAs should not be rasterized into a Blender render or depend on canvas focus.

## Performance as a measured project budget

Choose targets using the site's baseline and representative hardware/network. State that provisional targets are engineering choices, not guaranteed device capabilities. Record the initial poster and other critical bytes, deferred scene bytes, expanded texture memory, draw calls, geometry/material complexity, pixel ratio cap, frame/render time and primary page load/interaction measures where tooling permits.

Start with a small scene and a useful fallback. Reduce oversized textures, hidden geometry, layered transmission, dynamic shadows, postprocessing and unnecessary real-time lights before adding effects. Consider instancing/shared resources and on-demand rendering for scenes that do not need continuous animation. Avoid multiple independent full-page renderers when one coherent scene or a still suffices.

Do not infer smoothness from a desktop screenshot, transfer size or a successful build. Test the actual exported assets in the page on an accessible representative device/environment, with its limits documented. If a target is missed, simplify or propose a tradeoff within scope rather than claiming the original target was achieved.
