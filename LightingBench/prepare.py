"""Copy the current car and its dependencies into a throwaway Unity 6.7 project."""
import hashlib
import json
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCENE = "Assets/UnityCar.unity"
ASSET = "Assets/New Universal Render Pipeline Asset.asset"
VERSION = "6000.7.0f1"


def inputs(root):
    assets = root / "Assets"
    metas = {}
    for p in assets.rglob("*.meta"):
        m = re.search(rb"^guid: ([0-9a-f]{32})", p.read_bytes(), re.M)
        if m:
            metas[m[1]] = p.with_suffix("")
    queue = [root / SCENE, root / ASSET]
    seen = set()
    while queue:
        path = queue.pop()
        if path in seen or not path.is_file():
            continue
        if path.suffix.lower() in {".cs", ".dll", ".asmdef", ".js", ".boo", ".dylib", ".bundle", ".so"}:
            raise ValueError(f"Inspect new code dependency before adding it to the isolated replay: {path}")
        seen.add(path)
        meta = Path(str(path) + ".meta")
        if meta.exists():
            seen.add(meta)
            text = meta.read_bytes()
        else:
            text = b""
        if path.suffix.lower() in {".asset", ".prefab", ".mat", ".lighting", ".shadergraph", ".unity", ".anim", ".controller", ".cubemap"}:
            text += path.read_bytes()
        if path.name == "LightingData.asset":
            queue.extend(path.parent.glob("*.*"))
        for key in re.findall(rb'(?:guid: |guid\\?":\\?")([a-f0-9]{32})', text):
            if key in metas:
                queue.append(metas[key])
    for p in list(seen):
        for parent in p.parents:
            if parent == assets:
                break
            meta = Path(str(parent) + ".meta")
            if meta.is_file():
                seen.add(meta)
    return sorted(seen)


def prepare(work, tag, root=ROOT):
    dest = work / "receiver"
    target = dest / "Assets" / tag
    for name in ("ProjectSettings", "Packages"):
        (dest / name).mkdir(parents=True, exist_ok=True)
    (dest / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {VERSION}\n")
    deps = {f"com.unity.modules.{name}": "1.0.0" for name in
            "animation audio imageconversion imgui physics particlesystem screencapture ui jsonserialize".split()}
    deps.update({"com.unity.render-pipelines.universal": "17.7.0", "com.unity.ugui": "2.0.0"})
    (dest / "Packages/manifest.json").write_text(json.dumps(dict(dependencies=deps), indent=2))
    files = inputs(root)
    hashes = {}
    for src in files:
        rel = src.relative_to(root / "Assets")
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            shutil.copyfile(src, out)
        hashes[rel.as_posix()] = hashlib.sha256(src.read_bytes()).hexdigest()
    # This legacy scene refers to another scene's pre-2019 bake and requests Auto Generate.
    # Disable that implicit conversion and regenerate lighting once in the disposable copy.
    scene = target / "UnityCar.unity"
    text = scene.read_text()
    text = re.sub(r"(LightmapSettings:\n  m_ObjectHideFlags: 0\n  serializedVersion: )\d+\n  (?:m_GIWorkflowMode|m_BakeOnSceneLoad): \d+", r"\g<1>13\n  m_BakeOnSceneLoad: 0", text)
    text = text.replace("m_GIWorkflowMode: 0", "m_GIWorkflowMode: 1")
    text = re.sub(r"m_LightingDataAsset: .*", "m_LightingDataAsset: {fileID: 0}", text)
    scene.write_text(text)
    for folder in ("Runtime", "Editor"):
        for src in (HERE / folder).glob("*.cs"):
            out = target / "Bench" / folder / src.name
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out)
    (work / "inputs.json").write_text(json.dumps(hashes, indent=2))
    print(f"Prepared {len(files)} inputs for {SCENE}")
    return dest
