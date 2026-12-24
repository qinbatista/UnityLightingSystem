"""Build the car from the current checkout, measure all comparisons and save a new run."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

from cases import CASES
import device
from prepare import HERE, ROOT, VERSION, prepare
import report

HOME = Path.home()
SCRIPTS = HOME/".agents/skills/qin-unity-skills/unity-code-skill/scripts"
WORKSPACE = SCRIPTS/"unity_task_workspace.py"
WORKFLOW = HOME/".agents/skills/qin-codex-skills/workflow-skill/scripts"
ALLOC = WORKFLOW/"task_artifact_paths.py"
DAILY = SCRIPTS/"unity_cli_daily.py"
PY = [sys.executable,"-B"]
HUB = Path(f"/Applications/Unity/Hub/Editor/{VERSION}/Unity.app/Contents/MacOS/Unity")


def editor(work, project, step, method=None):
    log = work/(step+".log")
    args = ["-executeMethod",method] if method else []
    if DAILY.is_file() and (shutil.which("unity") or (HOME/".unity/bin/unity").exists()):
        os.environ["PATH"] += os.pathsep+str(HOME/".unity/bin")
        cmd = PY+[str(DAILY),"run",str(project),"--editor-version",VERSION,"--non-interactive",
                  "--no-pager","--timeout","1800","--no-tail","--log-file",str(log),"--"]+args
    else:
        cmd = [str(HUB),"-batchmode","-quit","-projectPath",str(project),"-logFile",str(log)]+args
    print("Unity · "+step,flush=True)
    with (work/(step+".cli")).open("w") as f:
        status = subprocess.run(cmd, cwd=work, stdout=f, stderr=subprocess.STDOUT).returncode
    marker = {"bake":"BENCH BAKE COMPLETE","build":"BENCH BUILD Succeeded"}.get(step)
    text = log.read_text(errors="replace") if log.is_file() else ""
    if status or "error CS" in text or (marker and marker not in text):
        raise RuntimeError(f"Inspect {log} and {step}.cli. Unity exit code {status}")


def execute(work, dest, demo):
    if work.parent != ROOT/"Cache" or not work.name.startswith("temp-") or (work/"receiver").exists():
        raise ValueError("Expected a new car workspace")
    tag = os.environ["UNITY_TEST_ASSET_TAG"]
    encoder = None if demo else report.ffmpeg(work)
    project = prepare(work, tag)
    editor(work,project,"import")
    editor(work,project,"bake","CarBake.Bake")
    editor(work,project,"build","BuildCar.Build")
    if not demo:
        for i, key in enumerate(CASES, 1):
            print(f"[{i:02d}/{len(CASES)}] ", end="", flush=True)
            folder = device.run_player(work, key)
            report.measure(folder)
        report.export(work, work/"Results", encoder)
    dest.mkdir(parents=True, exist_ok=False)
    if not demo:
        shutil.move(str(work/"Results"), str(dest/"Results"))
    shutil.move(str(work/"CarLab.app"), str(dest/"CarLab.app"))


def run(demo=False):
    if sys.platform != "darwin" or not HUB.is_file():
        raise SystemExit(f"Install the licensed macOS Unity {VERSION} Editor with Hub. Expected {HUB}")
    task = "unitycar-"+uuid.uuid4().hex
    dest = HERE/"Runs"/(datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+task[-6:])
    managed = WORKSPACE.exists() and ALLOC.exists() and sys.version_info >= (3,12)
    if managed:
        info = subprocess.check_output(PY+[str(ALLOC),"--project-root",str(ROOT),"--task-id",task,"--create"])
        work = Path(json.loads(info)["task_root"])
        common = ["--project",str(ROOT),"--run",str(work)]
        subprocess.run(PY+[str(WORKSPACE),"begin",*common,"--task",task],check=True)
        cmd = PY+[str(WORKSPACE),"exec",*common,"--",*PY,str(HERE/"run.py"),"--worker",dest.name]
    else:
        (ROOT/"Cache").mkdir(exist_ok=True)
        work = Path(tempfile.mkdtemp(dir=ROOT/"Cache",prefix="temp-unitycar-")).resolve()
        os.environ["UNITY_TEST_ASSET_TAG"] = "UnityTest_"+uuid.uuid4().hex
        cmd = PY+[str(HERE/"run.py"),"--worker",dest.name]
    print(f"Temporary project at {work}",flush=True)
    try:
        subprocess.run(cmd+(["--demo"] if demo else []),cwd=work,check=True)
    except BaseException:
        print(f"Run stopped. Diagnostic files remain in {work}",file=sys.stderr)
        raise
    if managed:
        subprocess.run(PY+[str(WORKSPACE),"close",*common,"--cleanup-tool",str(WORKFLOW/"task_cache_cleanup.py")],check=True)
    else:
        shutil.rmtree(work)
    return dest/("CarLab.app" if demo else "Results/index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo",action="store_true",help="Build and play the new showroom without benchmarking")
    parser.add_argument("--no-open",action="store_true",help="Keep the viewer closed after export")
    parser.add_argument("--worker",help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        if Path(args.worker).name != args.worker or args.worker in ("..","."):
            parser.error("Invalid run name")
        execute(Path.cwd(), HERE/"Runs"/args.worker, args.demo)
    else:
        result = run(args.demo)
        print(result)
        if not args.no_open:
            subprocess.run(["open",str(result)],check=True)
