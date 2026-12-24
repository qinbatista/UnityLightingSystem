# LightingBasics

Project files for *Unity Technical Artist: Lighting for Game Development*.

## UnityCar · record and compare 3D lighting

[Open the lab](LightingBench/README.md) for the current garage and new showroom. [Watch all 46 cases](LightingBench/Findings.md) with FPS, P95, CPU, GPU and resident memory or double-click [Run Lighting.command](Run%20Lighting.command) to bake, build and record from the current checkout. The [maintenance index](AI-INDEX.md) lists which inputs require a new measurement. These recordings extend the historical source inventory below.

## Revisit the exercises in Unity 6.7

Start with [the 82-scene inventory](Scene-audit.md). The original lesson notes and assets remain available under [Assets](Assets). The table below updates the conclusions for Unity 6000.7.0f1 with URP 17.7.0. Work in a copy so the original lighting data survives an import or a new bake.

[The reviewed revision](https://github.com/qinbatista/UnityLightingSystem/tree/18125350fee2968450eefd54b80a6bd076aa2190) declares [URP 14.0.8](Packages/manifest.json) and [excludes ProjectSettings](.gitignore). The original Editor, active quality tier and Graphics assignment are unknown. A disposable 6.7 project explicitly selected the supplied [URP asset](Assets/New%20Universal%20Render%20Pipeline%20Asset.asset) and [Universal Renderer](Assets/New%20Universal%20Render%20Pipeline%20Asset_Renderer.asset). The review loaded copies of the non-code assets twice, one scene at a time, without the old course scripts. Both reads agreed on the inventory. The 97 camera components, including inactive ones, requested Forward in this setup. The asset uses 1× MSAA, shadow distance 50, four cascades and 4096 main and additional shadow atlases. The renderer has SSAO enabled and lacks a native SSR feature. No original Player baseline, frame timings or automatic upgrade are implied.

## Twelve lighting checks

| Exercise | Current scene or lesson | What to test in 6.7 |
| --- | --- | --- |
| 1 · Direct light | One camera and two active Directional Lights, both requesting hard shadows. | Unity supports multiple cameras and directional lights. URP offers one real-time shadowed directional. Select the sun explicitly, then disable the fill and check the main shadow. Isolate ambient diffuse and environment reflections separately. |
| 2 · Shadows | One shadowed realtime directional. The notes conflate resolution, soft shadows and bias. | Hold atlas size constant and compare filtering. Tune shadow distance, cascade splits, depth and normal bias separately. Check acne, gaps and near-plane clipping under grazing light. New projects use slope-scale depth bias by default. Upgrades can preserve legacy behavior. |
| 3 · Spot and Point | A Spot is active. Bias was used as a distance control. | Set Range and cone angle for coverage. Use bias for self-shadowing. Compare one shadow view for a Spot with up to six for a Point. Evaluate diffuse bounce and specular reflection separately. |
| 4 · Cookies | Directional, Spot and Point are active. | Project a 2D cookie with the Spot. Use a cubemap cookie for the Point. A cookie modulates emitted light. Capture surroundings with a Reflection Probe. |
| 5 · Realtime GI | Two active lights, two cameras and Baked GI off. The old Enlighten switch survives in the settings. | Check direct light on a matte wall before evaluating bounce. Metallic changes the dielectric or conductor response. Smoothness controls highlight spread. Indirect Multiplier scales a contribution, while bounce count controls transport. For changing bounce test Surface Cache GI separately. |
| 6 · Baked GI | `BackedGI.lighting` has Baked GI off, an active Point configured as Baked and zero loaded maps. | Enable Baked GI in a dedicated Lighting Settings asset. Check stable contributors, receiver mode and UV charts, then Generate Lighting and reopen. Resolution sets texel density. Max Lightmap Size caps an atlas. Padding separates charts. Samples affect noise. |
| 7 · Environment | No active Light. The environment uses Skybox and reflection intensity 1. | Compare a matte sphere and a smooth metal sphere. Vary Lighting > Environment > Environment Lighting and Environment Reflections independently. Refresh the relevant bake and captures after changing the sky. |
| 8 · Ambient occlusion | Baked AO is selected, zero maps loaded, SSAO available on the test renderer. | With a valid bake compare baked AO and SSAO one at a time. Inspect contact shadows and screen edges before combining them. Avoid double darkening. |
| 9 · Area and emission | One active baked Rectangle and zero maps. Old notes require emission above 1. | In URP use baked Area lighting. Check material GI flags, emission color, Meta pass, geometry and bake. Disable Bloom and look for light on a neighboring wall. No universal intensity threshold of 1 applies. |
| 10 · Volume | Camera post-processing is on. The Global Volume is inactive. Its profile contains only Bloom and Channel Mixer. Two active 128-pixel baked Reflection Probes remain, with environment reflection intensity 0. | Activate a separate profile, check the camera mask and change one overridden property. Follow the reflection test below. Check the probe textures before judging the result. |
| 11 · Mixed lighting | Realtime sun, Baked Area and Mixed Spot with Shadowmask channel 0. Two maps loaded. Probe group inactive. | Check Contribute GI, Receive GI and rendering layers separately. A Mixed light can combine live direct with baked indirect. Compare Shadowmask with Distance Shadowmask across the shadow distance. The latter switches near static shadows to realtime. |
| 12 · Light Probes | Active group with 17 positions, Mixed Spot, Baked Area and two maps. | Move an actor through the doorway. Inspect probe anchor, coverage and leakage. Compare Light Probe Groups with a separately baked APV setup for larger receivers. Keep glossy reflections on a separate probe or SSR test. |

### Check shared references before rebaking

Exercises 6–10 point at exercise 5's Lighting Data Asset and loaded zero maps. Exercise 10 uses exercise 9's Lighting Settings. Exercise 12 uses exercise 11's settings. Exercises 11 and 12 share [exercise 10's Volume Profile](Assets/_Review/10_Volume/Scene/Global%20Volume%20Profile.asset). Duplicate and reassign shared assets in an isolated trial. Check references and bake output again after reopening each scene. Identically named files alongside a scene can be unused.

Unity 6.7 deprecates Enlighten Realtime GI and the Progressive CPU and GPU lightmappers. Evaluate the opt-in [Compute Light Baker](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/baking-before-runtime/configure/unity-compute-light-baker) for static lighting. For live bounce [Surface Cache GI](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/surface-cache-gi/set-up) has separate renderer, mesh buffer, batching and hardware requirements and replaces opaque baked indirect lighting. See the [6.7 changes](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67) and [Mixed lighting modes](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting-light-sources/components/configuring/lighting-mode/lighting-mode).

### Test three different reflection distances

1. Move a polished receiver across a Reflection Probe's influence box. Box Size, Box Offset and Blend Distance affect where the captured cubemap contributes. The probe's clipping planes and culling mask determine what it captures.
2. Hold the receiver still. Move the camera trigger across a Local Volume collider. Its Blend Distance controls where the camera begins to receive the overrides. A Global Volume provides a baseline across the scene for matching cameras.
3. On the camera's Universal Renderer add [Screen Space Reflection](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/reflection-probes/ssr/ssr-enable). In a matching Volume add Lighting > Screen Space Reflection. Override Marching Method to Linear. Vary [Max Ray Length and Ray Length Fade](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/reflection-probes/ssr/ssr-volume-reference) at fixed steps and camera position. These measure the reflected ray in world units. Pan the subject off screen to check the probe or sky fallback.

### Other scenes worth checking

- [ReflectionProbesComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/ReflectionProbesComplete.unity) and [ScreenSpaceReflectionsStart](Assets/Scenes/Start/SciFiCorridor/ScreenSpaceReflectionsStart.unity) contain active 256-pixel Realtime probes requesting Every Frame with No Time Slicing. For a stable corridor try a baked probe first. If doors change, compare scripted refresh after a change and measure capture spikes. A realtime probe still produces a cubemap.
- In [ScreenSpaceReflectionsComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/ScreenSpaceReflectionsComplete.unity) the realtime probe is inactive in the hierarchy. The legacy post-processing profile GUID `ae87931e564ded4419d3b19b98b256c5` lacks a matching tracked asset. Rebuild the intended comparison explicitly before concluding that native SSR runs.
- [2_Learning](Assets/_MyAssets/2_GI/2_Learning.unity) has Baked GI off. In [3_Learning](Assets/_MyAssets/2_GI/3_Learning.unity) the `Sphere (1)` prefab GUID `a06c582d9930a44db9cba6a3ff91a252` could not be resolved. Restore the original prefab before comparing lighting on that object.
- [UnityCar](Assets/UnityCar.unity) has a baked box-projected probe and an active Realtime `TopLight1`. Switch off the spot and move the camera to distinguish a direct highlight from the captured surroundings.

For few live lights begin with Forward. Compare Forward+ when receivers exceed the per-object limit. For many overlapping lights on opaque surfaces compare [Deferred and Deferred+](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/universal-render-pipeline/introduction/urp-concepts/rendering-paths/comparison) at comparable image quality on the target. Keep camera, exposure, animation and resolution fixed. Place the current frame on the left and the candidate on the right. Measure CPU and GPU frame time, memory and refresh spikes in a Player before choosing a winner.

![Lighting course cover](card.png)
