# Scene lighting inventory

[Review and interpretation](README.md) · [Recorded source](https://github.com/qinbatista/UnityLightingSystem/tree/18125350fee2968450eefd54b80a6bd076aa2190)

The table covers 82 scenes opened individually in a disposable Unity 6000.7.0f1 URP 17.7 project with the supplied Forward renderer explicitly selected. It counts active components after prefab expansion, before gameplay. Runtime scripts, additive lighting, the original Quality selection and Player performance remain unverified. Scene loading can run legacy bake or import work in the copy. With missing assets these counts describe only what loaded.

- **Baked GI** is the scene switch. **Maps** counts loaded LightmapSettings entries. **R / M / B** counts active Lights by their configured Realtime, Mixed and Baked modes. When Baked GI is off, the configured mode alone cannot establish a valid bake.
- **Points** counts authored positions in active Light Probe Groups. **Probes B / R / C** counts active Baked, Realtime and Custom Reflection Probes. **Volumes** counts active SRP Volume components. Legacy post-processing components and default profiles are outside this count.
- **Cameras** counts active camera components. A disabled camera or probe can be activated by gameplay later. A missing sphere prefab limits the third GI learning scene.

## Review exercises (12)

| Scene | Baked GI | Maps | R / M / B | Points | Probes B / R / C | Volumes | Cameras |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| [1_DirectLight 1/DirectLight](Assets/_Review/1_DirectLight%201/DirectLight.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [2_Shadow/Scene](Assets/_Review/2_Shadow/Scene.unity) | off | 0 | 1 / 0 / 0 | 0 | 1 / 0 / 0 | 0 | 1 |
| [3_SpotLightPointLight/Scene](Assets/_Review/3_SpotLightPointLight/Scene.unity) | off | 0 | 1 / 0 / 0 | 0 | 1 / 0 / 0 | 0 | 1 |
| [4_LightCookies/Scene](Assets/_Review/4_LightCookies/Scene.unity) | off | 0 | 3 / 0 / 0 | 0 | 1 / 0 / 0 | 0 | 1 |
| [5_RealTimeGI/Scene](Assets/_Review/5_RealTimeGI/Scene.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 2 |
| [6_BakedGI/Scene](Assets/_Review/6_BakedGI/Scene.unity) | off | 0 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 2 |
| [7_EnvironmentLight/Scene](Assets/_Review/7_EnvironmentLight/Scene.unity) | off | 0 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [8_AmbientOcclusion/Scene](Assets/_Review/8_AmbientOcclusion/Scene.unity) | on | 0 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [9_AreaLightEmissionLight/Scene](Assets/_Review/9_AreaLightEmissionLight/Scene.unity) | on | 0 | 0 / 0 / 1 | 0 | 1 / 0 / 0 | 0 | 1 |
| [10_Volume/Scene](Assets/_Review/10_Volume/Scene.unity) | on | 0 | 0 / 0 / 1 | 8 | 2 / 0 / 0 | 0 | 1 |
| [11_LayerMaskStaticAndRealTime/Scene](Assets/_Review/11_LayerMaskStaticAndRealTime/Scene.unity) | on | 2 | 1 / 1 / 1 | 0 | 0 / 0 / 0 | 1 | 1 |
| [12_LightProbs/Scene](Assets/_Review/12_LightProbs/Scene.unity) | on | 2 | 0 / 1 / 1 | 17 | 0 / 0 / 0 | 1 | 1 |

## Personal exercises (7)

| Scene | Baked GI | Maps | R / M / B | Points | Probes B / R / C | Volumes | Cameras |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| [2_GI/1_Learning](Assets/_MyAssets/2_GI/1_Learning.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [2_GI/2_Learning](Assets/_MyAssets/2_GI/2_Learning.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [2_GI/3_Learning](Assets/_MyAssets/2_GI/3_Learning.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [2_GI/4](Assets/_MyAssets/2_GI/4.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [3_Sci-Fi/1_areaLight](Assets/_MyAssets/3_Sci-Fi/1_areaLight.unity) | on | 1 | 0 / 0 / 2 | 0 | 0 / 0 / 0 | 0 | 1 |
| [3_Sci-Fi/2_emissionLight](Assets/_MyAssets/3_Sci-Fi/2_emissionLight.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [3_Sci-Fi/3_postProcessing](Assets/_MyAssets/3_Sci-Fi/3_postProcessing.unity) | on | 1 | 1 / 0 / 0 | 0 | 1 / 0 / 0 | 1 | 1 |

## Vehicle (1)

| Scene | Baked GI | Maps | R / M / B | Points | Probes B / R / C | Volumes | Cameras |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| [UnityCar](Assets/UnityCar.unity) | on | 1 | 1 / 0 / 0 | 0 | 1 / 0 / 0 | 1 | 1 |

## Starting scenes (32)

| Scene | Baked GI | Maps | R / M / B | Points | Probes B / R / C | Volumes | Cameras |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| [DirectLighting/DirectionalLightStart](Assets/Scenes/Start/DirectLighting/DirectionalLightStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightCookiesStart](Assets/Scenes/Start/DirectLighting/LightCookiesStart.unity) | off | 0 | 3 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightExplorerStart](Assets/Scenes/Start/DirectLighting/LightExplorerStart.unity) | on | 0 | 4 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightingOverviewStart](Assets/Scenes/Start/DirectLighting/LightingOverviewStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/PointLightStart](Assets/Scenes/Start/DirectLighting/PointLightStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/ShadowsStart](Assets/Scenes/Start/DirectLighting/ShadowsStart.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/SpotlightStart](Assets/Scenes/Start/DirectLighting/SpotlightStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/ThreePointLightingStart](Assets/Scenes/Start/DirectLighting/ThreePointLightingStart.unity) | on | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/AmbientOcclusionStart](Assets/Scenes/Start/GlobalIllumination/AmbientOcclusionStart.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/BakedGIStart](Assets/Scenes/Start/GlobalIllumination/BakedGIStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/EmissiveMaterialsStart](Assets/Scenes/Start/GlobalIllumination/EmissiveMaterialsStart.unity) | on | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/EnvironmentLightingStart](Assets/Scenes/Start/GlobalIllumination/EnvironmentLightingStart.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/EnvironmentReflectionsStart](Assets/Scenes/Start/GlobalIllumination/EnvironmentReflectionsStart.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/ImageBasedLightingStart](Assets/Scenes/Start/GlobalIllumination/ImageBasedLightingStart.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/LightmappingSettingsStart](Assets/Scenes/Start/GlobalIllumination/LightmappingSettingsStart.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/ProgressiveLightmapperStart](Assets/Scenes/Start/GlobalIllumination/ProgressiveLightmapperStart.unity) | on | 0 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/RealtimeGISettingsStart](Assets/Scenes/Start/GlobalIllumination/RealtimeGISettingsStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/RealtimeGIStart](Assets/Scenes/Start/GlobalIllumination/RealtimeGIStart.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/SkyboxesStart](Assets/Scenes/Start/GlobalIllumination/SkyboxesStart.unity) | on | 0 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/AreaLightStart](Assets/Scenes/Start/SciFiCorridor/AreaLightStart.unity) | on | 1 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/EmissiveMaterialsStart](Assets/Scenes/Start/SciFiCorridor/EmissiveMaterialsStart.unity) | on | 1 | 0 / 0 / 2 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/FPSCameraStart](Assets/Scenes/Start/SciFiCorridor/FPSCameraStart.unity) | on | 3 | 0 / 0 / 21 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/FinishingTouchesStart](Assets/Scenes/Start/SciFiCorridor/FinishingTouchesStart.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/LightBlockingStart](Assets/Scenes/Start/SciFiCorridor/LightBlockingStart.unity) | on | 2 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/LightProbesStart](Assets/Scenes/Start/SciFiCorridor/LightProbesStart.unity) | on | 7 | 0 / 2 / 11 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/MasksAndLayersStart](Assets/Scenes/Start/SciFiCorridor/MasksAndLayersStart.unity) | on | 3 | 1 / 0 / 23 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/MixedLightingStart](Assets/Scenes/Start/SciFiCorridor/MixedLightingStart.unity) | on | 1 | 2 / 0 / 12 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/PostProcessVolumesStart](Assets/Scenes/Start/SciFiCorridor/PostProcessVolumesStart.unity) | on | 4 | 0 / 2 / 23 | 39 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/PostProcessingStart](Assets/Scenes/Start/SciFiCorridor/PostProcessingStart.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/PostProcessingV2Start](Assets/Scenes/Start/SciFiCorridor/PostProcessingV2Start.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/ReflectionProbesStart](Assets/Scenes/Start/SciFiCorridor/ReflectionProbesStart.unity) | on | 0 | 0 / 2 / 11 | 39 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/ScreenSpaceReflectionsStart](Assets/Scenes/Start/SciFiCorridor/ScreenSpaceReflectionsStart.unity) | on | 4 | 0 / 2 / 23 | 39 | 0 / 1 / 0 | 0 | 1 |

## Completed scenes (30)

| Scene | Baked GI | Maps | R / M / B | Points | Probes B / R / C | Volumes | Cameras |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| [DirectLighting/DirectionalLightComplete](Assets/Scenes/_CompletedScenes/DirectLighting/DirectionalLightComplete.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightCookiesComplete](Assets/Scenes/_CompletedScenes/DirectLighting/LightCookiesComplete.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightExplorerAltDark](Assets/Scenes/_CompletedScenes/DirectLighting/LightExplorerAltDark.unity) | off | 0 | 4 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightExplorerAltRed](Assets/Scenes/_CompletedScenes/DirectLighting/LightExplorerAltRed.unity) | on | 0 | 5 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/LightExplorerAltYellow](Assets/Scenes/_CompletedScenes/DirectLighting/LightExplorerAltYellow.unity) | on | 0 | 4 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/PointLightComplete](Assets/Scenes/_CompletedScenes/DirectLighting/PointLightComplete.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/ShadowsComplete](Assets/Scenes/_CompletedScenes/DirectLighting/ShadowsComplete.unity) | off | 0 | 2 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/SpotlightComplete](Assets/Scenes/_CompletedScenes/DirectLighting/SpotlightComplete.unity) | off | 0 | 3 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [DirectLighting/ThreePointLightingComplete](Assets/Scenes/_CompletedScenes/DirectLighting/ThreePointLightingComplete.unity) | off | 0 | 4 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/AmbientOcclusionComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/AmbientOcclusionComplete.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/BakedGIComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/BakedGIComplete.unity) | on | 5 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/EnvironmentLightingComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/EnvironmentLightingComplete.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/EnvironmentReflectionsComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/EnvironmentReflectionsComplete.unity) | on | 0 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/ImageBasedLightingComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/ImageBasedLightingComplete.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/LightmappingSettingsComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/LightmappingSettingsComplete.unity) | on | 2 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/ProgressiveLightmapperComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/ProgressiveLightmapperComplete.unity) | on | 2 | 0 / 0 / 3 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/RealtimeGIComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/RealtimeGIComplete.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/RealtimeGISettingsComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/RealtimeGISettingsComplete.unity) | off | 0 | 1 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [GlobalIllumination/SkyboxesComplete](Assets/Scenes/_CompletedScenes/GlobalIllumination/SkyboxesComplete.unity) | on | 1 | 0 / 0 / 1 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/AreaLightComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/AreaLightComplete.unity) | on | 2 | 0 / 0 / 2 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/EmissiveMaterialsComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/EmissiveMaterialsComplete.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/FPSCameraComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/FPSCameraComplete.unity) | on | 3 | 1 / 0 / 23 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/FinishingTouchesComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/FinishingTouchesComplete.unity) | on | 3 | 0 / 0 / 21 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/LightProbesComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/LightProbesComplete.unity) | on | 0 | 0 / 2 / 11 | 39 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/MasksAndLayersComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/MasksAndLayersComplete.unity) | on | 3 | 2 / 0 / 24 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/MixedLightingComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/MixedLightingComplete.unity) | on | 7 | 0 / 2 / 11 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/PostProcessVolumesComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/PostProcessVolumesComplete.unity) | on | 4 | 0 / 2 / 23 | 39 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/PostProcessingV2Complete](Assets/Scenes/_CompletedScenes/SciFiCorridor/PostProcessingV2Complete.unity) | on | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 | 1 |
| [SciFiCorridor/ReflectionProbesComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/ReflectionProbesComplete.unity) | on | 0 | 0 / 2 / 23 | 39 | 0 / 1 / 0 | 0 | 1 |
| [SciFiCorridor/ScreenSpaceReflectionsComplete](Assets/Scenes/_CompletedScenes/SciFiCorridor/ScreenSpaceReflectionsComplete.unity) | on | 4 | 0 / 2 / 23 | 39 | 0 / 0 / 0 | 0 | 1 |
