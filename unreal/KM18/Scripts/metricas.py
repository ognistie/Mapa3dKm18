"""Resume os CSV do CsvProfiler (tempo em ms). O cabecalho completo e o da penultima/ultima linha, pois colunas surgem durante a captura."""
import csv, glob, os, sys
b = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved/Profiling/CSV") if len(sys.argv) < 2 else sys.argv[1]
for f in sorted(glob.glob(b + "/*.csv")):
    R = list(csv.reader(open(f, encoding="utf-8", errors="ignore"))); H = [r for r in R if "FrameTime" in r]; h = max(H, key=len); D = [r for r in R if r and "FrameTime" not in r and not r[0].startswith("[")]; print(os.path.basename(f), "quadros", len(D))
    for k in ("FrameTime", "GameThreadTime", "RenderThreadTime", "GPUTime", "PhysicalUsedMB", "GPUMem/LocalUsedMB"):
        if k not in h: continue
        i = h.index(k); v = sorted(float(r[i]) for r in D if len(r) > i and r[i])
        if v: print(f"  {k:20} media {sum(v)/len(v):8.1f}  p50 {v[len(v)//2]:8.1f}  p95 {v[int(len(v)*.95)]:8.1f}  max {v[-1]:8.1f}  soma {sum(v)/1000:6.1f}s")
