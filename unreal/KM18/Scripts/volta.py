"""Le Saved/volta.log (jogo aberto com -Volta) e resume a caminhada pela calcada: extensao, trechos sem avanco e quedas."""
import os, re, sys
P = []; C = {}; b = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved/volta.log")
for l in open(b, encoding="utf-8", errors="ignore"):
    m = re.search(r"CARRO (\S+) X=(-?[\d.]+) Y=(-?[\d.]+)", l)
    if m: C.setdefault(m[1], []).append((float(m[2]) / 100, float(m[3]) / 100))
    m = re.search(r"-(\d+)\.(\d+)\.(\d+):(\d+)\].*VOLTA_D (-?[\d.]+) X=(-?[\d.]+) Y=(-?[\d.]+) Z=(-?[\d.]+)", l)
    if m: h, mi, s, ms, *r = m.groups(); P.append((int(h) * 3600 + int(mi) * 60 + int(s) + int(ms) / 1000, *(float(v) / 100 for v in r)))
if not P: sys.exit("sem registro")
tot = sum(min(5, ((a[2] - b[2]) ** 2 + (a[3] - b[3]) ** 2) ** .5) for a, b in zip(P, P[1:])); print(f"{P[-1][0]-P[0][0]:.0f} s reais, andou {tot:.0f} m, rota de {min(p[1] for p in P):.0f} a {max(p[1] for p in P):.0f} m, z {min(p[4] for p in P):.1f} a {max(p[4] for p in P):.1f}")
i = 0
for j in range(1, len(P)):                                             # parado: menos de 0,5 m em 2 s reais (6 s de jogo)
    if ((P[j][2] - P[i][2]) ** 2 + (P[j][3] - P[i][3]) ** 2) ** .5 > .5:
        if P[j][0] - P[i][0] > 2: print(f"parou {P[j][0]-P[i][0]:.0f} s em x={P[i][2]:.1f} y={P[i][3]:.1f} (rota {P[i][1]:.0f} m)")
        i = j
if P[-1][0] - P[i][0] > 2: print(f"TRAVOU {P[-1][0]-P[i][0]:.0f} s em x={P[i][2]:.1f} y={P[i][3]:.1f} (rota {P[i][1]:.0f} m)")
for k, v in sorted(C.items()):
    d = [((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for a, b in zip(v, v[1:])]; print(f"{k}: {len(v)} amostras, andou {sum(d):.0f} m, parado em {sum(q < .05 for q in d) / max(1, len(d)):.0%}, fim x={v[-1][0]:.1f} y={v[-1][1]:.1f}")
