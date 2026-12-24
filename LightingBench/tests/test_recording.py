"""Check both the published material and known failure modes without launching Unity."""
from pathlib import Path
import json
import sys
import unittest
import zipfile

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(LAB))
import prepare
import report
from cases import CASES


class CarRecording(unittest.TestCase):
    def test_replay_inputs_and_media(self):
        snapshots = LAB/"Results"
        payload = report.read(snapshots,"data")
        self.assertEqual([r["id"] for r in payload["records"]], list(CASES))
        self.assertEqual((len(CASES),payload["rounds"],payload["frames"],payload["clip"]),(46,3,480,48))
        with zipfile.ZipFile(snapshots/"evidence.zip") as archive:
            inputs = json.loads(archive.read("inputs.json"))
            self.assertEqual(set(inputs),{p.relative_to(LAB.parent/"Assets").as_posix()
                                          for p in prepare.inputs(LAB.parent)})
            for name,expected in inputs.items():
                self.assertEqual(report.digest((LAB.parent/"Assets"/name).read_bytes()),expected,name)
            for name,expected in payload["sources"].items():
                self.assertEqual(report.digest((LAB/name).read_bytes()),expected,name)
            for item in payload["records"]:
                key = item["id"]
                for ext in ("mp4","jpg"):
                    name = key+"."+ext
                    self.assertEqual(report.digest((snapshots/"media"/name).read_bytes()),payload["media"][name])
                self.assertEqual(item["ref"], CASES[key]["ref"])
                self.assertEqual(item["metrics"]["frames"],1440)
                self.assertGreater(item["metrics"]["gpuFrames"],0)
                self.assertGreater(item["metrics"]["gpuSamples"],0)
                states = [json.loads(archive.read(key+"/"+name+".json")) for name in ("state","inside","outside")]
                report.validate(key,*states)

    def test_renderer_fallback_collider_and_frozen_cube(self):
        saved = LAB/"Results/evidence.zip"
        with zipfile.ZipFile(saved) as archive:
            for key in ("local","deferred","each","mask"):
                state,inside,outside = [json.loads(archive.read(key+"/"+n+".json")) for n in ("state","inside","outside")]
                if key=="local":
                    inside["ssr"]=outside["ssr"]
                if key=="deferred":
                    state["path"]="Forward"
                if key=="mask":
                    state["maskMaps"]=0
                if key=="each":
                    outside["probeVersion"]=state["probeVersion"]
                with self.subTest(key=key),self.assertRaises(ValueError):
                    report.validate(key,state,inside,outside)

    def test_no_presentation_work_in_the_timing_loop(self):
        code = (LAB/"Runtime/CarRun.cs").read_text()
        clock = code.split("double cpu0 = CpuSeconds();",1)[1].split("double cpu1=CpuSeconds();",1)[0]
        self.assertIn("rig.Pose",clock)
        self.assertIn("FrameTimingManager",clock)
        for work in ("ReadPixels","EncodeToJPG","File.","Debug.Log"):
            self.assertNotIn(work,clock)
        self.assertIn("strictShaderVariantMatching = true",(LAB/"Editor/BuildCar.cs").read_text())
