using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

public static class CarBake
{
    public static string PathFor(string id) => CarScene.Root + "/Bench/" + id + ".unity";

    public static void Bake()
    {
        CarScene.Setup();
        BakeOne("Current", LightmapBakeType.Realtime, MixedLightingMode.Shadowmask);
        BakeOne("Key", LightmapBakeType.Realtime, MixedLightingMode.IndirectOnly);
        BakeOne("Indirect", LightmapBakeType.Mixed, MixedLightingMode.IndirectOnly);
        BakeOne("Mask", LightmapBakeType.Mixed, MixedLightingMode.Shadowmask);
        BakeOne("Static", LightmapBakeType.Baked, MixedLightingMode.IndirectOnly);
        Debug.Log("BENCH BAKE COMPLETE");
    }

    static void BakeOne(string id, LightmapBakeType type, MixedLightingMode mode)
    {
        if (File.Exists(PathFor(id)) && Directory.Exists(Path.ChangeExtension(PathFor(id), null)) &&
            File.Exists(Path.Combine(CarScene.Work, id + ".done"))) return;
        var scene = EditorSceneManager.OpenScene(CarScene.Source, OpenSceneMode.Single);
        var output = PathFor(id);
        if (!EditorSceneManager.SaveScene(scene, output)) throw new IOException(output);
        Lightmapping.lightingDataAsset = null;
        Lightmapping.Clear();
        var settings = new LightingSettings {
            name = id, bakedGI = true, mixedBakeMode = mode, lightmapResolution = 10,
            lightmapMaxSize = 512, directSampleCount = 16, indirectSampleCount = 64,
            environmentSampleCount = 32, maxBounces = 2, lightmapPadding = 3
        };
        AssetDatabase.CreateAsset(settings, output + ".lighting");
        Lightmapping.lightingSettings = settings;
        var light = CarScene.Find<Light>("TopLight1");
        light.lightmapBakeType = type;
        if (id != "Current")
        {
            light.transform.position = new Vector3(-1, 4.29f, 0.4f);
            light.spotAngle = 80;
            light.innerSpotAngle = 45;
            light.range = 7;
            light.color = new Color(0.72f,0.89f,1);
            light.shadows = LightShadows.Soft;
            light.bounceIntensity = 1;
            var group = CarScene.Find<LightProbeGroup>("Light Probe Group");
            group.gameObject.SetActive(true);
            group.enabled = true;
            var car = CarScene.Find<Transform>("Car");
            var renderers = car.GetComponentsInChildren<MeshRenderer>();
            var box = renderers[0].bounds;
            foreach (var r in renderers) box.Encapsulate(r.bounds);
            var pts = new System.Collections.Generic.List<Vector3>();
            for (int i=-2;i<=2;i++)
                for (int j=0;j<3;j++)
                    for (int k=-3;k<=3;k++)
                        pts.Add(group.transform.InverseTransformPoint(new Vector3(box.center.x + i, box.min.y + 0.25f + j, box.center.z + k)));
            group.probePositions = pts.ToArray();
            // Compare the very same baked scene with the car sampling its charts or the probe field.
            foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if (!r.enabled || !r.TryGetComponent<MeshFilter>(out var filter) || !filter.sharedMesh) continue;
                GameObjectUtility.SetStaticEditorFlags(r.gameObject, GameObjectUtility.GetStaticEditorFlags(r.gameObject) | StaticEditorFlags.ContributeGI);
                r.receiveGI = ReceiveGI.Lightmaps;
            }
        }
        Lightmapping.bakeOnSceneLoad = Lightmapping.BakeOnSceneLoadMode.Never;
        EditorSceneManager.SaveScene(scene);
        var watch = System.Diagnostics.Stopwatch.StartNew();
        bool ok = Lightmapping.Bake();
        EditorSceneManager.SaveScene(scene);
        AssetDatabase.SaveAssets();
        var maps = LightmapSettings.lightmaps;
        int maskCount = maps.Count(m => m.shadowMask);
        string proof = $"BENCH BAKED {id} ok={ok} seconds={watch.Elapsed.TotalSeconds:F2} maps={maps.Length} mask={maskCount} probes={LightmapSettings.lightProbes?.count} lamp={light.bakingOutput.lightmapBakeType} channel={light.bakingOutput.occlusionMaskChannel} engine={settings.lightmapper}";
        Debug.Log(proof);
        File.AppendAllText(Path.Combine(CarScene.Work, "bakes.txt"), proof + "\n");
        if (!ok || maps.Length < 1 || (type != LightmapBakeType.Realtime && !light.bakingOutput.isBaked) || (id == "Mask" && maskCount < 1))
            throw new InvalidOperationException(proof);
        File.WriteAllText(Path.Combine(CarScene.Work, id + ".done"), proof);
    }
}
