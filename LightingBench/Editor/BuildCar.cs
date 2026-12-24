using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering.Universal;

public static class BuildCar
{
    static void AddFeature<T>(UniversalRendererData data) where T : ScriptableRendererFeature
    {
        if (data.rendererFeatures.Any(f => f is T)) return;
        var feature = ScriptableObject.CreateInstance<T>();
        feature.name = typeof(T).Name;
        feature.SetActive(true);
        AssetDatabase.AddObjectToAsset(feature, data);
        data.rendererFeatures.Add(feature);
        data.SetDirty();
    }

    public static void Build()
    {
        var asset = CarScene.Setup();
        var first = asset.rendererDataList[0] as UniversalRendererData;
        if (first == null || first.renderingMode != RenderingMode.Forward)
            throw new InvalidOperationException("Source renderer changed. Review baseline and update the comparison matrix.");
        PlayerSettings.strictShaderVariantMatching = true;
        var so = new SerializedObject(asset);
        so.FindProperty("m_SoftShadowsSupported").boolValue = true;
        var list = so.FindProperty("m_RendererDataList");
        var paths = new[]{RenderingMode.Forward, RenderingMode.ForwardPlus, RenderingMode.Deferred,
            RenderingMode.DeferredPlus, RenderingMode.Forward, RenderingMode.Forward, RenderingMode.Forward};
        list.arraySize = paths.Length;
        for (int i=1; i<paths.Length; i++)
        {
            var path = CarScene.Root + "/Bench/Renderer" + i + ".asset";
            if (!File.Exists(path) && !AssetDatabase.CopyAsset(AssetDatabase.GetAssetPath(first), path))
                throw new IOException(path);
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(path);
            renderer.renderingMode = paths[i];
            if (i == 4) AddFeature<ScreenSpaceReflectionRendererFeature>(renderer);
            if (i == 5) AddFeature<SurfaceCacheGIRendererFeature>(renderer);
            if (i == 6) renderer.rendererFeatures.Clear();
            EditorUtility.SetDirty(renderer);
            list.GetArrayElementAtIndex(i).objectReferenceValue = renderer;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(asset);
        AssetDatabase.SaveAssets();
        var scenes = new[]{"Current","Indirect","Mask","Static","Key"}.Select(CarBake.PathFor).ToArray();
        foreach (var scene in scenes) if (!File.Exists(scene)) throw new IOException(scene);
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
            scenes = scenes, locationPathName = Path.Combine(CarScene.Work,"CarLab.app"),
            target = BuildTarget.StandaloneOSX, options = BuildOptions.CleanBuildCache
        });
        Debug.Log($"BENCH BUILD {report.summary.result} bytes={report.summary.totalSize}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new InvalidOperationException($"Player build failed with {report.summary.totalErrors} errors.");
    }
}
