using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor.Rendering;
using UnityEditor.Build;
using UnityEngine;
using UnityEngine.Rendering;

// This lives only in the generated project. Limit permutation growth across four renderers.
// Preserve the combinations exercised by the car and require strict variant matching.
public sealed class CarVariants : IPreprocessShaders
{
    public int callbackOrder => int.MaxValue;
    static readonly HashSet<string> Never = new HashSet<string> {
        "_MAIN_LIGHT_SHADOWS_CASCADE","_MAIN_LIGHT_SHADOWS_SCREEN","_ADDITIONAL_LIGHTS_VERTEX",
        "DYNAMICLIGHTMAP_ON","_LIGHT_COOKIES","_VOLUMETRIC_FOG","_FOG_VOLUMETRIC","_LIGHT_LAYERS",
        "DEBUG_DISPLAY","LOD_FADE_CROSSFADE","_DEFERRED_MIXED_LIGHTING",
        "_WRITE_RENDERING_LAYERS","INSTANCING_ON","DOTS_INSTANCING_ON","LIGHTMAP_BICUBIC_SAMPLING",
        "_DBUFFER_MRT1","_DBUFFER_MRT2","_DBUFFER_MRT3","EVALUATE_SH_VERTEX","EVALUATE_SH_MIXED"
    };

    static ulong Key(string k)
    {
        switch(k)
        {
            case "_MAIN_LIGHT_SHADOWS": return 1;
            case "_ADDITIONAL_LIGHT_SHADOWS": return 2;
            case "_REFLECTION_PROBE_BLENDING": return 4;
            case "_REFLECTION_PROBE_BOX_PROJECTION": return 8;
            case "REFLECTION_PROBE_ROTATION": return 16;
            case "_EXPOSURE": return 32;
            case "_FOG_ANALYTIC": return 64;
            case "_ADDITIONAL_LIGHTS": return 128;
            case "_CLUSTER_LIGHT_LOOP": return 256;
            case "_REFLECTION_PROBE_ATLAS": return 512;
            case "DIRLIGHTMAP_COMBINED": return 1024;
            case "LIGHTMAP_ON":return 2048;
            case "SHADOWS_SHADOWMASK":return 4096;
            case "LIGHTMAP_SHADOW_MIXING":return 8192;
            case "_SCREEN_SPACE_OCCLUSION":return 16384;
            case "_SCREEN_SPACE_IRRADIANCE":return 32768;
            case "_SCREEN_SPACE_REFLECTION":return 65536;
            case "_SHADOWS_SOFT":return 131072;
            case "_RENDER_PASS_ENABLED":return 262144;
            default:return 0;
        }
    }

    static bool Keep(ulong bits,ulong available, bool deferred)
    {
        bool Has(string name) => (bits & Key(name)) != 0;
        bool Optional(string name) => (available & Key(name)) == 0 || Has(name);
        if (deferred)
            return !Has("SHADOWS_SHADOWMASK") && !Has("LIGHTMAP_SHADOW_MIXING") &&
                !Has("_SHADOWS_SOFT") && !Has("_SCREEN_SPACE_IRRADIANCE") && !Has("_SCREEN_SPACE_REFLECTION");
        if ((bits & (available & 127)) != (available & 127)) return false;
        if ((available&3072)==3072 && Has("LIGHTMAP_ON")!=Has("DIRLIGHTMAP_COMBINED")) return false;
        if ((available&768)==768 && Has("_CLUSTER_LIGHT_LOOP")!=Has("_REFLECTION_PROBE_ATLAS")) return false;
        if (Has("_CLUSTER_LIGHT_LOOP"))
            return !Has("_ADDITIONAL_LIGHTS") && !Has("_SHADOWS_SOFT") &&
                !Has("_SCREEN_SPACE_REFLECTION") && !Has("_SCREEN_SPACE_IRRADIANCE") &&
                !Has("SHADOWS_SHADOWMASK") && !Has("LIGHTMAP_SHADOW_MIXING") && Optional("LIGHTMAP_ON");
        if (!Optional("_ADDITIONAL_LIGHTS")) return false;
        if (Has("LIGHTMAP_SHADOW_MIXING") && !Optional("SHADOWS_SHADOWMASK")) return false;
        if (Has("SHADOWS_SHADOWMASK") && (!Optional("LIGHTMAP_ON") ||
            Has("_SCREEN_SPACE_REFLECTION") || Has("_SCREEN_SPACE_IRRADIANCE"))) return false;
        if (Has("_SCREEN_SPACE_REFLECTION") && (!Optional("LIGHTMAP_ON") || Has("_SHADOWS_SOFT") || Has("_SCREEN_SPACE_IRRADIANCE"))) return false;
        return true;
    }

    public void OnProcessShader(Shader shader, ShaderSnippetData snippet, IList<ShaderCompilerData> data)
    {
        bool lit = shader.name == "Universal Render Pipeline/Lit";
        bool deferred = shader.name.Contains("Deferred") && shader.name.StartsWith("Hidden/Universal Render Pipeline");
        if (!lit && !deferred) return;
        int total=data.Count;
        if (total<2) return;
        ulong available=0;
        var masks=new ulong[total];
        for(int i=0;i<total;i++)
        {
            ulong mask=0;
            foreach (var keyword in data[i].shaderKeywordSet.GetShaderKeywords())
            {
                if (Never.Contains(keyword.name)) { mask=ulong.MaxValue; break; }
                mask |= Key(keyword.name);
            }
            masks[i]=mask;
            if (mask!=ulong.MaxValue) available |= mask;
        }
        int use=0;
        for(int i=0;i<total;i++)
            if (masks[i]!=ulong.MaxValue && Keep(masks[i],available,deferred))
                data[use++]=data[i];
        for(int i=total-1;i>=use;i--) data.RemoveAt(i);
        Debug.Log($"BENCH VARIANTS {shader.name} {snippet.passName} {snippet.shaderType} {total} -> {use} {available}");
    }
}
