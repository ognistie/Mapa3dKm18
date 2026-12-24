"""Mostra o que custou caro nos quadros longos de um rastreamento do Unreal (-trace=cpu,frame).
Uso: python Scripts/engasgo.py Saved/Traces/x.utrace [limite_ms=50] [quantos=10]. Duas passagens: os quadros e, depois, so as janelas dos piores."""
import csv, math, os, subprocess, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
t = os.path.abspath(sys.argv[1]).replace("\\", "/"); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 50.; n = int(sys.argv[3]) if len(sys.argv) > 3 else 10; b = t[:-7]
ue = "C:/Users/%s/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealInsights.exe" % os.environ["USERNAME"]
def exporta(cmds):
    open(b + ".rsp", "w").write("\n".join(cmds) + "\n"); subprocess.run([ue, f"-OpenTraceFile={t}", "-NoUI", "-AutoQuit", f"-ABSLOG={b}_insights.log", f"-ExecOnAnalysisCompleteCmd=@={b}.rsp"], timeout=170)
def le(k):
    E = []
    for r in csv.DictReader(open(f"{b}_{k}.csv", encoding="utf-8", errors="ignore")):
        try: math.isfinite(float(r["Duration"])) and E.append((float(r["StartTime"]), float(r["Duration"]), int(r["Depth"]), r["TimerName"]))
        except (ValueError, KeyError, TypeError): pass
    return sorted(E)
cols = "-columns=ThreadName,TimerName,StartTime,Duration,Depth"
exporta([f'TimingInsights.ExportTimingEvents "{b}_q.csv" {cols} -threads=GameThread -timers="FEngineLoop::Tick,FEngineLoop_Tick"'])
F = le("q"); d = sorted(e[1] * 1000 for e in F); ini = F[0][0]; print(f"quadros {len(F)}  mediana {d[len(d)//2]:.1f}  p95 {d[int(len(d)*.95)]:.1f}  p99 {d[int(len(d)*.99)]:.1f}  pior {d[-1]:.0f} ms;  acima de {lim:.0f} ms: {sum(v > lim for v in d)}")
P = sorted(sorted((e for e in F if e[1] * 1000 > lim), key=lambda e: -e[1])[:n]); c = []
for i, e in enumerate(P): c += [f'TimingInsights.ExportTimingEvents "{b}_w{i}{k}.csv" {cols} -threads="{th}" -startTime={e[0]:.6f} -endTime={e[0]+e[1]:.6f}' for k, th in (("g", "GameThread"), ("r", "RenderThread*"))]
if c: exporta(c)
def proprio(E):
    c = collections.Counter(); p = []
    for s, dd, dep, nm in E:
        while p and p[-1][0] >= dep: p.pop()
        c[nm] += dd * 1000
        if p: c[p[-1][1]] -= dd * 1000
        p.append((dep, nm))
    return c
for i, e in enumerate(P):
    print(f"t={e[0]-ini:6.1f}s {e[1]*1000:5.0f} ms")
    for k in "gr":
        f = f"{b}_w{i}{k}.csv"
        if os.path.exists(f): print("   ", "jogo  " if k == "g" else "render", "; ".join(f"{a[:64]} {v:.0f}" for a, v in proprio(le(f"w{i}{k}")).most_common(6))); os.remove(f)
