using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// Compiled exclusively in the generated 6.7 copy.
public static class CarScene
{
    public static string Root => "Assets/" + Environment.GetEnvironmentVariable("UNITY_TEST_ASSET_TAG");
    public static string Work => Path.GetFullPath(Path.Combine(Application.dataPath, "../.."));
    public static string Source => Root + "/UnityCar.unity";
    public static string PipelinePath => Root + "/New Universal Render Pipeline Asset.asset";
    public static T Find<T>(string name) where T : Component =>
        UnityEngine.Object.FindObjectsByType<T>(FindObjectsInactive.Include, FindObjectsSortMode.None)
            .First(x => x.name == name && x.gameObject.scene == SceneManager.GetActiveScene());

    public static UniversalRenderPipelineAsset Setup()
    {
        var asset = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(PipelinePath);
        if (!asset) throw new InvalidOperationException("Missing car pipeline");
        GraphicsSettings.defaultRenderPipeline = asset;
        QualitySettings.renderPipeline = asset;
        PlayerSettings.colorSpace = ColorSpace.Linear;
        PlayerSettings.enableFrameTimingStats = true;
        PlayerSettings.runInBackground = true;
        PlayerSettings.defaultScreenWidth = 1280;
        PlayerSettings.defaultScreenHeight = 720;
        PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
        PlayerSettings.companyName = "Qin";
        PlayerSettings.productName = "CarLightingLab";
        PlayerSettings.SetStaticBatchingForPlatform(BuildTarget.StandaloneOSX, false);
        UnityEditor.Rendering.EditorGraphicsSettings.defaultMeshBufferTarget = DefaultMeshBufferTarget.Raw;
        QualitySettings.vSyncCount = 0;
        AssetDatabase.SaveAssets();
        return asset;
    }

    public static void Inspect()
    {
        var asset = Setup();
        EditorSceneManager.OpenScene(Source);
        Camera c = Camera.main;
        var car = Find<Transform>("Car");
        var models = car.GetComponentsInChildren<Renderer>();
        var b = models[0].bounds;
        foreach (var m in models) b.Encapsulate(m.bounds);
        Debug.Log($"BENCH camera={c.transform.position} rot={c.transform.eulerAngles} fov={c.fieldOfView} mask={c.cullingMask} post={c.GetUniversalAdditionalCameraData().renderPostProcessing} car={b} renderers={models.Length}");
        foreach (var p in UnityEngine.Object.FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None))
            Debug.Log($"BENCH probe={p.name} box={p.bounds} capture={p.transform.position} baked={p.bakedTexture} mask={p.cullingMask}");
        foreach (var p in UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None))
            Debug.Log($"BENCH light={p.name} pos={p.transform.position} mask={p.cullingMask} range={p.range}");
        Debug.Log($"BENCH maps={LightmapSettings.lightmaps.Length} hdr={asset.supportsHDR} layer={car.gameObject.layer} meter={asset.renderScale} path={asset.rendererDataList[0].name}");
        var rt = RenderTexture.GetTemporary(1280,720,24);
        c.targetTexture = rt;
        for (int i=0;i<3;i++) c.Render();
        RenderTexture.active = rt;
        var tex = new Texture2D(1280,720,TextureFormat.RGB24,false);
        tex.ReadPixels(new Rect(0,0,1280,720),0,0);
        File.WriteAllBytes(Path.Combine(Work,"original.png"),tex.EncodeToPNG());
        RenderTexture.active = null;
        c.targetTexture = null;
        RenderTexture.ReleaseTemporary(rt);
    }
}
