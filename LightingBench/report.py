"""Validate measurements and export an offline viewer. Never infer a missing counter."""
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import zipfile
from cases import CASES
from prepare import HERE, VERSION

FRAMES = 480
ROUNDS = 3
CLIP = 48


def ffmpeg(work):
    binary = shutil.which("ffmpeg")
    if binary:
        return binary
    try:
        import imageio_ffmpeg
    except ImportError:
        dest = work / "encoder"
        subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-cache-dir",
                        "--only-binary=:all:", "--target", str(dest), "imageio-ffmpeg>=0.5,<1"], check=True)
        sys.path.insert(0, str(dest))
        import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_text())


def rows(folder, name):
    with (folder / (name + ".csv")).open() as fp:
        return list(csv.DictReader(fp))


def pct(values, q):
    if not values:
        return None
    return sorted(values)[math.ceil(len(values) * q) - 1]


def validate(key, state, inside, outside):
    path = {"plus":"ForwardPlus", "manyPlus":"ForwardPlus", "deferred":"Deferred",
            "manyDeferred":"Deferred", "deferredPlus":"DeferredPlus", "manyDeferredPlus":"DeferredPlus"}
    checks = {
        "renderer": state["path"] == path.get(key, "Forward"),
        "engine": state["engine"] == VERSION and state["api"] == "Metal",
        "output": state["screen"] == "1280x720" and state["msaa"] == 1,
        "scale": math.isclose(state["scale"], {"current":2, "economy":.8}.get(key, 1), abs_tol=.001),
        "baked maps": state["maps"] > 0,
        "soft shadows": state["soft"],
        "post": state["post"] == (key != "noPost"),
        "volume": state["global"] == (key != "noVolume"),
        "AO": (state["ao"] == "off") == (key in ("economy", "noAO")),
        "Surface Cache": state["surface"] == (key == "surface")
    }
    if key in ("key","moving","surface","indirect","probes","unlitProbes","mask","distance","static"):
        mode = "Mixed" if state["scene"] in ("Indirect","Mask") else "Baked" if key == "static" else "Realtime"
        checks["light mode"] = state["key"] == "Spot/"+mode+"/Soft" and state["probes"] == 105
    if key in ("mask", "distance"):
        checks["shadowmask"] = state["maskMaps"] > 0 and state["shadowMode"] == (
            "Shadowmask" if key == "mask" else "DistanceShadowmask")
    if key.startswith("many"):
        checks["overlap"] = state["lights"] == 13
    if key in ("local","masked"):
        checks["volume crossing"] = (inside["ssr"] == ("Linear/12/1" if key == "local" else "Linear/12/0")
                                      and outside["ssr"] == "Linear/12/0")
    if key in ("short", "long", "hierarchy", "local", "masked"):
        checks["SSR"] = "ScreenSpaceReflectionRendererFeature" in state["features"] and state["ssr"] != "off"
    if key in ("each", "sliced", "lowProbe"):
        checks["refresh"] = (state["probe"] == "Realtime/EveryFrame/"+("64" if key == "lowProbe" else "128")
                             and outside["probeVersion"] > state["probeVersion"])
    if key == "once":
        checks["capture"] = state["probe"].startswith("Realtime/ViaScripting/128") and state["probeVersion"] > 0
    if key in ("balanced", "showroom", "ssao", "aoNear"):
        checks["AO settings"] = state["ao"] == {"ssao":"SSAO/Medium/100","aoNear":"GTAO/Medium/4"}.get(key, "GTAO/Low/14")
    targets = {"bare":"Spot/Realtime/None","hard":"Spot/Realtime/Hard","sun":"Directional/Realtime/Soft",
               "point":"Point/Realtime/Soft","off":"off"}
    if key in targets:
        checks["key"] = state["key"] == targets[key]
    if key == "budgetShadow":
        checks["shadow atlas"] = state["shadowAtlas"] == 1024
    if key == "custom":
        checks["custom cube"] = state["probe"].startswith("Custom/") and state["probe"].endswith("/128")
    if key == "none":
        checks["probe disabled"] = state["probe"] == "off"
    if key == "smallBox":
        checks["probe bounds"] = state["boxSize"] == "(1.00, 1.00, 1.00)"
    if key == "noBox":
        checks["projection"] = not state["boxProjection"]
    if key in ("current","native","balanced","showroom"):
        checks["source"] = (state["key"] == "Spot/Realtime/None" and state["probe"] == "Baked/OnAwake/128"
                            and state["lights"] == (3 if key == "showroom" else 1))
    if key in ("short","long","hierarchy"):
        checks["SSR settings"] = state["ssr"] == {"short":"Linear/4/1","long":"Linear/12/1",
                                                  "hierarchy":"Hierarchical/12/1"}[key]
    wrong = [label for label, good in checks.items() if not good]
    if wrong:
        raise ValueError(f"{key} changed. Inspect {wrong} against the new receiver. Observed {state}")


def measure(folder):
    key = folder.name
    log = (folder / "player.log").read_text(errors="replace")
    if ("CAR COMPLETE "+key not in log or "Exception:" in log or "Shader error" in log
            or ("variant " in log and "not found." in log)):
        raise ValueError(f"Incomplete or invalid Player run for {key}")
    state, inside, outside = (read(folder, name) for name in ("state","inside","outside"))
    validate(key, state, inside, outside)
    windows, frames, device = (rows(folder, name) for name in ("windows","frames","gpu"))
    if len(windows) != ROUNDS or len(frames) != ROUNDS*FRAMES:
        raise ValueError(f"Incomplete sampling for {key}")
    durations = []
    gpu = []
    rss = []
    thread = []
    stamps = set()
    passes = []
    whole = []
    for i, w in enumerate(windows):
        samples = frames[i*FRAMES:(i+1)*FRAMES]
        elapsed = float(w["elapsedMs"])
        if (int(w["frames"]) != FRAMES or int(w["round"]) != i or elapsed <= 0
                or abs(sum(float(t["wallMs"]) for t in samples)-elapsed) > .05):
            raise ValueError(f"Bad time window for {key}")
        passes.append(round(FRAMES*1000 / elapsed,2))
        whole.extend(float(s["devicePct"]) for s in device if s["devicePct"] and
                     int(w["startUnixMs"]) <= int(s["unixMs"]) < int(w["endUnixMs"]))
        for index, sample in enumerate(samples):
            if int(sample["round"]) != i or int(sample["index"]) != index or float(sample["wallMs"]) <= 0:
                raise ValueError(f"Bad frame sequence for {key}")
            durations.append(float(sample["wallMs"]))
            if float(sample["rssMiB"]) > 0:
                rss.append(float(sample["rssMiB"]))
            stamp = int(sample["frameStamp"])
            if stamp and stamp not in stamps:
                stamps.add(stamp)
                if float(sample["gpuMs"]) > 0:
                    gpu.append(float(sample["gpuMs"]))
                if float(sample["mainThreadMs"]) > 0:
                    thread.append(float(sample["mainThreadMs"]))
    total = sum(float(w["elapsedMs"]) for w in windows)
    cpu = [float(w["processCpuMs"]) for w in windows]
    def avg(values):
        return statistics.fmean(values) if values else None
    metrics = dict(fps=len(durations)*1000/total, meanMs=avg(durations), p50=pct(durations,.5),
                   p95=pct(durations,.95), p99=pct(durations,.99), worstMs=max(durations),
                   cpuPct=100*sum(cpu)/total if min(cpu)>0 else None,
                   cpuMs=sum(cpu)/len(durations) if min(cpu)>0 else None, mainMs=avg(thread),
                   gpuPct=avg(whole), gpuMs=avg(gpu), gpuP95=pct(gpu,.95),
                   rss=avg(rss), peakRSS=max(rss) if rss else None,
                   unity=avg([float(w["unityMiB"]) for w in windows]),
                   gpuSamples=len(whole), gpuFrames=len(gpu), frames=len(durations))
    return dict(**CASES[key], metrics={k:round(v,3) if v is not None else None for k,v in metrics.items()},
                state=state, passes=passes, crossing=[inside["ssr"],outside["ssr"]],
                probeVersions=[s["probeVersion"] for s in (state,inside,outside)])


def encode(binary, folder, out):
    target = out / "media"
    target.mkdir(exist_ok=True)
    if len(list(folder.glob("???.jpg"))) != CLIP:
        raise ValueError(f"Missing views in {folder}")
    shutil.copyfile(folder / "000.jpg", target / (folder.name+".jpg"))
    subprocess.run([binary,"-v","error","-y","-framerate","16","-i",str(folder / "%03d.jpg"),
                    "-frames:v",str(CLIP),"-an","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                    "-c:v","libx264","-threads","4","-crf","19","-preset","fast","-colorspace","bt709",
                    "-movflags","+faststart",str(target / (folder.name+".mp4"))],check=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def export(work, out, binary):
    out.mkdir(exist_ok=True, parents=True)
    records = [measure(work/"raw"/key) for key in CASES]
    inputs = read(work, "inputs")
    sources = {f.relative_to(HERE).as_posix():digest(f.read_bytes()) for f in
               [*HERE.glob("*/*.cs"), *HERE.glob("*.py"), HERE/"viewer.html"] if f.is_file()}
    payload = dict(records=records, bakes=(work/"bakes.txt").read_text().splitlines(),
                   inputHash=digest(json.dumps(inputs, sort_keys=True).encode()),
                   inputs=len(inputs), sources=sources, rounds=ROUNDS, frames=FRAMES, clip=CLIP)
    with zipfile.ZipFile(out/"evidence.zip", "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name in ("inputs.json", "bakes.txt"):
            z.write(work/name, name)
        for key in CASES:
            folder = work/"raw"/key
            for name in ("state.json", "inside.json", "outside.json", "frames.csv", "windows.csv", "gpu.csv"):
                z.write(folder/name, key+"/"+name)
            encode(binary,folder,out)
    payload["media"] = {p.name:digest(p.read_bytes()) for p in sorted((out/"media").iterdir())}
    with (out/"measurements.csv").open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.writer(f)
        table.writerow(["id","reference","title",*records[0]["metrics"],"round1","round2","round3"])
        for item in records:
            table.writerow([item["id"], item["ref"], item["title"], *item["metrics"].values(), *item["passes"]])
    (out/"data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    (out/"index.html").write_text((HERE/"viewer.html").read_text().replace(
        "__CAR_DATA__",json.dumps(payload, ensure_ascii=False).replace("</","<\\/")))
    print(f"Verified {len(records)} cases → {out / 'index.html'}")
