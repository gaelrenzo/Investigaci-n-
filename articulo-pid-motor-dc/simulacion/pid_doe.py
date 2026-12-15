"""Experimento por simulación: PID de posición de un motor DC (articulación robótica).
Diseño factorial 2^3 con réplicas + puntos centrales, ANOVA, regresión múltiple,
optimización y comparación ZN vs optimizada.
Modelo: G(s) = K / (s (tau s + 1)) [rad/V], retardo de cómputo/PWM T_d,
control discreto Ts, saturación ±12 V, cuantización de encoder.
"""
import numpy as np, pandas as pd, itertools, json, sys, os
OUT = os.path.dirname(os.path.abspath(__file__))   # los resultados se guardan junto al script
if not hasattr(np, "trapezoid"): np.trapezoid = np.trapz
import statsmodels.formula.api as smf
import statsmodels.api as sm
from scipy import optimize, stats

rng = np.random.default_rng(2026)
K0, TAU0 = 0.90, 0.08          # rad/(V s), s  (motorreductor 12 V ~ 100 rpm, con eslabón)
TD, TS, VMAX = 0.010, 0.005, 12.0
CPR = 1320                     # cuentas/vuelta (11 PPR x 30:1 x 4)
REF = np.pi / 2                # escalón de 90°
TEND = 3.0
DT = 0.0005                    # paso de integración

def simulate(kp, ki, kd, K=K0, tau=TAU0, noise=True):
    n = int(TEND / DT); steps_per_ctrl = int(TS / DT); delay_n = int(TD / TS)
    th = w = 0.0; u = 0.0; integ = 0.0; e_prev = None
    ubuf = [0.0] * (delay_n + 1)
    t_arr = np.arange(n) * DT; th_arr = np.zeros(n)
    dfilt = 0.0; N = 20.0
    for i in range(n):
        if i % steps_per_ctrl == 0:
            meas = np.round(th / (2*np.pi/CPR)) * (2*np.pi/CPR)
            e = REF - meas
            if e_prev is None: e_prev = e
            # derivada filtrada (sobre el error)
            dfilt = (dfilt + N * (e - e_prev)) / (1 + N * TS)
            e_prev = e
            u_unsat = kp*e + ki*integ + kd*dfilt
            uc = float(np.clip(u_unsat, -VMAX, VMAX))
            if abs(u_unsat) < VMAX or np.sign(e) != np.sign(u_unsat):
                integ += e * TS            # anti-windup por integración condicional
            ubuf.append(uc); u = ubuf.pop(0)
        # dinámica: tau*w' + w = K*u  ;  th' = w   (+ perturbación de fricción)
        fric = 0.0
        if noise:
            fric = 0.02 * np.sign(w)       # fricción de Coulomb equivalente [V]
        dw = (K*(u - fric) - w) / tau
        w += dw*DT; th += w*DT
        th_arr[i] = th
    return t_arr, th_arr

def metrics(t, th):
    y = th / REF
    mp = max(0.0, (y.max() - 1) * 100)
    outside = np.where(np.abs(y - 1) > 0.02)[0]
    ts = t[outside[-1]] + DT if len(outside) else 0.0
    iae = np.trapezoid(np.abs(REF - th), t)
    return mp, ts, iae

def run(kp, ki, kd):
    K = K0 * rng.normal(1, 0.03); tau = TAU0 * rng.normal(1, 0.08)   # variación de carga/montaje
    return metrics(*simulate(kp, ki, kd, K, tau))

# --- Ziegler-Nichols (oscilación sostenida) en el modelo nominal
def ultimate():
    f = lambda w: np.arctan(TAU0*w) + w*(TD + TS/2) - np.pi/2
    wu = optimize.brentq(f, 0.1, 500)
    mag = K0 / (wu*np.sqrt(1 + (TAU0*wu)**2))
    return 1/mag, 2*np.pi/wu
Ku, Tu = ultimate()
ZN = dict(kp=0.6*Ku, ki=1.2*Ku/Tu, kd=0.075*Ku*Tu)

# --- niveles del factorial
LV = dict(kp=(10.0, 25.0), ki=(0.0, 20.0), kd=(0.3, 1.2))
def decode(x, f): lo, hi = LV[f]; return (lo+hi)/2 + x*(hi-lo)/2

rows = []
order = []
for rep in range(3):
    for a, b, c in itertools.product([-1, 1], repeat=3):
        order.append((a, b, c, rep+1))
for _ in range(4): order.append((0, 0, 0, 0))
rng.shuffle(order)   # aleatorización
for k, (a, b, c, rep) in enumerate(order, 1):
    kp, ki, kd = decode(a, 'kp'), decode(b, 'ki'), decode(c, 'kd')
    mp, ts, iae = run(kp, ki, kd)
    rows.append(dict(corrida=k, A=a, B=b, C=c, Kp=kp, Ki=ki, Kd=kd, replica=rep,
                     Mp=round(mp, 2), ts=round(ts, 3), IAE=round(iae, 4)))
df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, 'datos_factorial.csv'), index=False)

out = {'Ku': Ku, 'Tu': Tu, 'ZN': ZN}
fact = df[df.replica > 0]
models = {}
for resp in ['Mp', 'ts', 'IAE']:
    m = smf.ols(f'{resp} ~ A*B*C', data=fact).fit()
    an = sm.stats.anova_lm(m, typ=2)
    out[resp] = dict(anova=an.round(4).to_dict(), params=m.params.round(4).to_dict(),
                     pvalues=m.pvalues.round(4).to_dict(), r2=m.rsquared, r2adj=m.rsquared_adj)
    # curvatura: media centros vs media factorial
    cen = df[df.replica == 0][resp]
    out[resp]['curv'] = dict(mean_fact=fact[resp].mean(), mean_center=cen.mean(),
                             p=stats.ttest_ind(fact[resp], cen, equal_var=False).pvalue)
    # modelo reducido: términos con p<0.05 + jerarquía
    models[resp] = m

# --- optimización: min IAE s.a. Mp <= 5 %, en la región codificada
def pred(resp, x):
    d = pd.DataFrame([dict(A=x[0], B=x[1], C=x[2])])
    return float(models[resp].predict(d)[0])
best = None
for x in itertools.product(np.linspace(-1, 1, 21), repeat=3):
    if pred('Mp', x) <= 5.0:
        v = pred('IAE', x)
        if best is None or v < best[0]: best = (v, x)
xo = best[1]
OPT = dict(kp=decode(xo[0], 'kp'), ki=decode(xo[1], 'ki'), kd=decode(xo[2], 'kd'))
out['OPT'] = dict(coded=xo, gains=OPT, pred_IAE=best[0], pred_Mp=pred('Mp', xo), pred_ts=pred('ts', xo))

# --- comparación ZN vs optimizada (5 réplicas cada una)
comp = []
for name, g in [('ZN', ZN), ('OPT', OPT)]:
    for r in range(5):
        mp, ts, iae = run(g['kp'], g['ki'], g['kd'])
        comp.append(dict(sintonia=name, Mp=mp, ts=ts, IAE=iae))
cdf = pd.DataFrame(comp); cdf.to_csv(os.path.join(OUT, 'datos_comparacion.csv'), index=False)
out['comp'] = {}
for resp in ['Mp', 'ts', 'IAE']:
    a = cdf[cdf.sintonia == 'ZN'][resp]; b = cdf[cdf.sintonia == 'OPT'][resp]
    t = stats.ttest_ind(a, b, equal_var=False)
    out['comp'][resp] = dict(ZN_mean=a.mean(), ZN_sd=a.std(), OPT_mean=b.mean(), OPT_sd=b.std(), t=t.statistic, p=t.pvalue)

json.dump(out, open(os.path.join(OUT, 'resultados.json'), 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
