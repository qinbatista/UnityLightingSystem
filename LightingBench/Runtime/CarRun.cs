using System;
using System.Collections;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.SceneManagement;
using Clock = System.Diagnostics.Stopwatch;

public sealed class CarRun : MonoBehaviour
{
    static string Arg(string name, string fallback)
    {
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args,name);
        return i>=0 && i+1<args.Length ? args[i+1] : fallback;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch()
    {
        var go = new GameObject("Car demo and recorder");
        DontDestroyOnLoad(go);
        go.AddComponent<CarRun>();
    }

    [DllImport("libSystem.B.dylib")] static extern int getrusage(int who, IntPtr data);
    [DllImport("libSystem.B.dylib")] static extern int getpid();
    [DllImport("libproc.dylib")] static extern int proc_pidinfo(int pid, int flavor, ulong arg, IntPtr buffer, int size);
    readonly FrameTiming[] timings = new FrameTiming[1];
    IntPtr scratch;

    double CpuSeconds()
    {
        if (getrusage(0,scratch)!=0) return -1;
        // Darwin 64-bit struct rusage starts with user and system timevals.
        return Marshal.ReadInt64(scratch,0)+Marshal.ReadInt32(scratch,8)/1e6+
               Marshal.ReadInt64(scratch,16)+Marshal.ReadInt32(scratch,24)/1e6;
    }

    double ResidentMiB()
    {
        // PROC_PIDTASKINFO, pti_resident_size.
        return proc_pidinfo(getpid(),4,0,scratch,512)>=16 ? Marshal.ReadInt64(scratch,8)/1048576.0 : -1;
    }

    void OnDestroy()
    {
        if (scratch != IntPtr.Zero) Marshal.FreeHGlobal(scratch);
    }

    static long Epoch() => DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
    static double Millis(long ticks) => 1000.0*ticks/Clock.Frequency;

    struct Sample
    {
        public double ms, cpu, gpu, thread, memory;
        public ulong stamp;
    }

    IEnumerator Start()
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        var id = Arg("-case","showroom");
        var folder = Arg("-recordTo","");
        int count = int.Parse(Arg("-frames","480"));
        int rounds = int.Parse(Arg("-rounds","3"));
        int clips = int.Parse(Arg("-clip","48"));
        Application.runInBackground = true;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = -1;
        if (CarRig.SceneFor(id)!=0)
            yield return SceneManager.LoadSceneAsync(CarRig.SceneFor(id));
        yield return Resources.UnloadUnusedAssets();
        var rig = new CarRig(id);
        if (string.IsNullOrEmpty(folder))
        {
            rig.Camera.targetTexture = null;
            Application.targetFrameRate = 60;
            while (true)
            {
                rig.Pose(Time.unscaledTime/10);
                yield return null;
            }
        }
        Directory.CreateDirectory(folder);
        scratch = Marshal.AllocHGlobal(512);
        var samples = new Sample[count];
        var table = new StringBuilder("round,index,wallMs,cpuFrameMs,gpuMs,mainThreadMs,frameStamp,rssMiB\n");
        var windows = new StringBuilder("round,startUnixMs,endUnixMs,frames,elapsedMs,processCpuMs,unityMiB\n");
        GC.Collect();
        int warm = int.Parse(Arg("-warm","144"));
        for (int i=0;i<warm;i++)
        {
            rig.Pose(i/(float)warm);
            FrameTimingManager.CaptureFrameTimings();
            yield return null;
        }
        string state = rig.Observe();
        File.WriteAllText(Path.Combine(folder,"state.json"),state);
        Debug.Log("CAR READY " + id + " " + state);
        for (int round=0; round<rounds;round++)
        {
            // Exclude allocation, file output, camera resets and frame timing pipeline latency.
            for (int i=-12;i<0;i++)
            {
                rig.Pose(i/(float)count);
                FrameTimingManager.CaptureFrameTimings();
                yield return null;
            }
            long begin = Epoch();
            double cpu0 = CpuSeconds();
            long first = Clock.GetTimestamp(), last=first;
            for (int i=0;i<count;i++)
            {
                rig.Pose(i/(float)count);
                FrameTimingManager.CaptureFrameTimings();
                yield return null;
                long now = Clock.GetTimestamp();
                bool valid = FrameTimingManager.GetLatestTimings(1,timings)>0;
                samples[i] = new Sample {
                    ms=Millis(now-last), cpu=valid ? timings[0].cpuFrameTime : 0,
                    gpu=valid ? timings[0].gpuFrameTime : 0, stamp=valid ? timings[0].frameStartTimestamp : 0,
                    thread=valid ? timings[0].cpuMainThreadFrameTime : 0,
                    memory=i%8==0 || i==count-1 ? ResidentMiB() : -1
                };
                last=now;
            }
            double cpu1=CpuSeconds();
            long end=Epoch();
            windows.AppendLine($"{round},{begin},{end},{count},{Millis(last-first):F4},{(cpu1-cpu0)*1000:F4},{Profiler.GetTotalAllocatedMemoryLong()/1048576.0:F2}");
            for(int i=0;i<count;i++)
            {
                var s=samples[i];
                table.AppendLine($"{round},{i},{s.ms:F5},{s.cpu:F5},{s.gpu:F5},{s.thread:F5},{s.stamp},{s.memory:F3}");
            }
        }
        File.WriteAllText(Path.Combine(folder,"frames.csv"),table.ToString());
        File.WriteAllText(Path.Combine(folder,"windows.csv"),windows.ToString());
        // Recording is a separate traversal and uses a fixed camera phase for all cases.
        var tex = new Texture2D(1280,720,TextureFormat.RGB24,false);
        for (int i=-12;i<clips;i++)
        {
            rig.Pose(i/(float)clips);
            yield return null;
            if (i<0) continue;
            if (i==clips/4 || i==clips*3/4)
                File.WriteAllText(Path.Combine(folder,i==clips/4 ? "inside.json":"outside.json"),rig.Observe());
            var saved = RenderTexture.active;
            RenderTexture.active=rig.Target;
            tex.ReadPixels(new Rect(0,0,1280,720),0,0,false);
            RenderTexture.active=saved;
            File.WriteAllBytes(Path.Combine(folder,$"{i:D3}.jpg"),tex.EncodeToJPG(i==0 ? 97:90));
        }
        Debug.Log("CAR COMPLETE " + id);
        Application.Quit(0);
    }
}
