"""Robustez: aplica las sintonías Ziegler–Nichols y optimizada (Kp=25, Ki=0, Kd=1,2)
a 100 plantas con K y tau sorteados de forma uniforme entre 70 % y 130 % de sus
valores nominales. Usa el modelo de pid_doe.py. Escribe robustez.json junto al script."""
import os, json, numpy as np
OUT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(OUT, 'pid_doe.py'), encoding='utf-8').read()
exec(src[:src.index('# --- niveles del factorial')])   # carga el modelo, metrics() y las ganancias ZN
OPT = dict(kp=25.0, ki=0.0, kd=1.2)
r = np.random.default_rng(7)
res = {'ZN': [], 'OPT': []}
for i in range(100):
    K = K0 * r.uniform(0.7, 1.3); tau = TAU0 * r.uniform(0.7, 1.3)
    for n, g in [('ZN', ZN), ('OPT', OPT)]:
        res[n].append(metrics(*simulate(g['kp'], g['ki'], g['kd'], K, tau)))
out = {}
for n, v in res.items():
    a = np.array(v)
    out[n] = dict(Mp_mean=a[:, 0].mean(), Mp_max=a[:, 0].max(),
                  frac_Mp_le5=float((a[:, 0] <= 5).mean()), ts_med=float(np.median(a[:, 1])),
                  ts_max=a[:, 1].max(), frac_ts_lt3=float((a[:, 1] < 2.99).mean()),
                  IAE_mean=a[:, 2].mean(), IAE_max=a[:, 2].max())
print(json.dumps(out, indent=1, default=float))
json.dump(out, open(os.path.join(OUT, 'robustez.json'), 'w'), indent=1, default=float)
