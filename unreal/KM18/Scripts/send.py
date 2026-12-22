"""Envia um script ao editor aberto com bridge.py e imprime a resposta."""
import sys, os, time, uuid
r = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved", "Bridge")
src = sys.stdin.read() if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read()
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 90
n = f"{time.time():.3f}-{uuid.uuid4().hex[:6]}"
t = os.path.join(r, "in", n + ".tmp"); open(t, "w", encoding="utf-8").write(src); os.replace(t, t[:-4] + ".py")
o = os.path.join(r, "out", n + ".txt"); end = time.time() + wait
while time.time() < end:
    if os.path.exists(o):
        s = open(o, encoding="utf-8").read(); sys.stdout.reconfigure(encoding="utf-8"); print(s); sys.exit(0 if s.startswith("OK") else 1)
    time.sleep(.2)
print("PENDENTE", n); sys.exit(2)
