# UnityCar lighting lab

[Compare all 46 cases](Findings.md) · [Measurements](Results/measurements.csv) · [Player samples](Results/evidence.zip) · [Maintenance route](../AI-INDEX.md)

| Current · reconstructed | Candidate · showroom |
| --- | --- |
| [![Current view](Results/media/current.jpg)](Results/media/current.mp4) | [![Showroom view](Results/media/showroom.jpg)](Results/media/showroom.mp4) |

Open [Results/index.html](Results/index.html) locally with the adjacent media directory. GitHub's source preview does not execute the page. Select a comparison, play both recordings, drag the frame control or enable continuous replay. The first image shows the current state on the left. The reference selector supports alternate pairs. The original controlled comparison remains in each explanation.

## Reproduce

On a signed-in macOS desktop use a licensed Unity Hub installation of 6000.7.0f1, Apple Silicon, Python 3.9+ with pip and FFmpeg with libx264. The tested configuration used Python 3.12 and imageio-ffmpeg 0.8.2. If FFmpeg is missing, the runner can load an existing imageio-ffmpeg or fetch a compatible wheel into the disposable workspace. A fresh import may need Unity package access. Use the same screen and keep the device idle. Quit other builds and games before comparing small differences.

Double-click [Run Lighting.command](../Run%20Lighting.command) or run from the repository root.

```sh
./Run\ Lighting.command
./Run\ Lighting.command --no-open
./Run\ Lighting.command --demo
```

Choose one command. The default opens a new report after measuring all cases. The second leaves the viewer closed. The third builds and opens only the new showroom. Open `CarLab.app` from a previous run for immediate playback. The showroom loops its camera at a 60 FPS target. The benchmark removes the cap and measures offscreen render throughput. A windowed Metal Player runs once per case. The raw editor, Player and import logs stay in the named temporary run if execution stops.

No original Assets, Packages or scene scripts are modified. The standalone command builds a fresh receiver under ignored Cache and publishes only completed runs to `LightingBench/Runs/<id>`. With the installed Qin helpers it uses their registered workspace and daily CLI runner. It never replaces the checked-in Results. Use [the maintenance route](../AI-INDEX.md) before adapting it to another car, game or Editor.

## Measurement contract

- The repository excluded ProjectSettings and declared URP 14.0.8. The comparison reconstructs the supplied camera, top spot, materials, Forward renderer and legacy profile under URP 17.7.0. The old LightingData was incompatible. All sides receive a fresh bake at 10 texels/unit, 512 atlas cap, 16 direct, 64 indirect and 32 environment samples, two bounces. Progressive GPU timing is recorded per bake. These fast bakes help compare settings. Inspect light leaks, noise and UV seams at production quality before shipping.
- Use a common linear, single-sample, 1280×720 render target. Enable soft-shadow support, raw mesh buffers, frame timing stats and strict shader variants. Disable static batching for the dynamic GI path. The original top spot has shadows disabled. Hold lights, trajectory, scale and receiver constant except where expressly varied. Current runs at scale 2. The single-variable native control runs at scale 1. The new showroom adds two unshadowed accents, ACES, color adjustment, low GTAO and restrained bloom. It is an art option. The large throughput gain comes primarily from lowering scale.
- Warm 144 frames, then sample 3 rounds of 480 with a 12-frame lead-in each. Use elapsed monotonic time for throughput. Take process CPU deltas using getrusage, resident memory with proc_pidinfo every eight frames and at round end, Unity allocated memory at round end, and unique FrameTiming GPU and CPU samples. Align IOKit device utilization sampled about every 50 ms to each window. Missing counters are unknown. CPU percentages can exceed 100. The GPU reading includes all applications. GPU timings can overlap multiple frames. Never add RSS and Unity memory or claim a VRAM measurement.
- After timing, replay 48 poses at matched camera phase and encode three silent seconds at 16 FPS. Scene loads, initial shader work, a one-time probe capture, disk output and encoding are outside the comparison. The experiments omit gameplay, a moving vehicle, high-speed streaming, temperature stabilization, APV, far shadow transitions and mobile frame pacing. A more demanding workload can reverse rankings.
- Verify frame and input provenance with the [Qin Optimization verifier](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/lighting-results.md). Run `python3 -B -m unittest discover -s LightingBench/tests` for the receiver checks. Investigate shader and state failures before accepting replacement evidence. The early Player logged an ObjectDispatcher history warning on non-Surface Cache scenes. The surface case used active tracking. Inspect real captures and GI convergence before relying on that feature for a game.
