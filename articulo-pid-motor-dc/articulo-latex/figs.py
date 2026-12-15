import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
CF=FuncFormatter(lambda v,p: ("%g"%v).replace(".",","))
plt.rcParams.update({"font.family":"serif","font.serif":["Liberation Serif"],"mathtext.fontset":"stix","pdf.fonttype":42,"font.size":8,"axes.linewidth":0.6,
  "lines.linewidth":1.0,"legend.fontsize":7,"figure.dpi":300,"axes.formatter.use_locale":False})
K0,TAU0,TD,TS,VMAX,CPR,REF,TEND,DT=0.90,0.08,0.010,0.005,12.0,1320,np.pi/2,3.0,0.0005
def simulate(kp,ki,kd,K=K0,tau=TAU0):
    n=int(TEND/DT);spc=int(TS/DT);dn=int(TD/TS)
    th=w=u=integ=0.0;e_prev=None;ub=[0.0]*(dn+1);t=np.arange(n)*DT;out=np.zeros(n);uo=np.zeros(n);df=0.0;N=20.0
    for i in range(n):
        if i%spc==0:
            m=np.round(th/(2*np.pi/CPR))*(2*np.pi/CPR);e=REF-m
            if e_prev is None:e_prev=e
            df=(df+N*(e-e_prev))/(1+N*TS);e_prev=e
            uu=kp*e+ki*integ+kd*df;uc=float(np.clip(uu,-VMAX,VMAX))
            if abs(uu)<VMAX or np.sign(e)!=np.sign(uu):integ+=e*TS
            ub.append(uc);u=ub.pop(0)
        dw=(K*(u-0.02*np.sign(w))-w)/tau;w+=dw*DT;th+=w*DT;out[i]=th;uo[i]=u
    return t,out,uo
Ku,Tu=91.13,0.204
zn=(0.6*Ku,1.2*Ku/Tu,0.075*Ku*Tu);opt=(25,0,1.2)
t,a,ua=simulate(*zn);_,b,ub=simulate(*opt)
fig,ax=plt.subplots(2,1,figsize=(3.4,3.2),sharex=True,gridspec_kw={"height_ratios":[2,1]})
ax[0].axhspan(90*0.98,90*1.02,color="0.88",lw=0)
ax[0].axhline(90,color="0.4",lw=0.5,ls="--")
ax[0].plot(t,np.degrees(a),color="#c0392b",label="Ziegler–Nichols")
ax[0].plot(t,np.degrees(b),color="#1f4e79",label="Optimizada")
ax[0].set_ylabel("Posición θ (°)");ax[0].set_ylim(0,112);ax[0].legend(loc="lower right",frameon=False)
ax[1].plot(t,ua,color="#c0392b");ax[1].plot(t,ub,color="#1f4e79")
ax[1].set_ylabel("Tensión u (V)");ax[1].set_xlabel("Tiempo (s)");ax[1].set_xlim(0,1.5);ax[1].set_ylim(-13,13)
for x in ax:
    x.grid(lw=0.3,color="0.85");x.xaxis.set_major_formatter(CF);x.yaxis.set_major_formatter(CF)
fig.tight_layout(pad=0.3);fig.savefig("fig_respuesta.pdf")
print("ZN Mp",(a.max()/REF-1)*100,"OPT Mp",(b.max()/REF-1)*100)
# interacción Kp x Kd (medias de la tabla 5, promediadas sobre Ki)
fig,ax=plt.subplots(figsize=(3.4,2.1))
lo=[(4.87+16.37)/2,(17.73+18.71)/2];hi=[(0.00+16.31)/2,(3.02+3.11)/2]
ax.plot([10,25],lo,"o-",color="#c0392b",ms=4,label=r"$K_d$ = 0,3")
ax.plot([10,25],hi,"s-",color="#1f4e79",ms=4,label=r"$K_d$ = 1,2")
ax.axhline(5,color="0.4",lw=0.5,ls="--");ax.text(10.3,5.6,"límite 5 %",fontsize=7,color="0.3")
ax.set_xticks([10,25]);ax.set_xlabel(r"$K_p$ (V/rad)");ax.set_ylabel(r"$M_p$ medio (%)");ax.set_xlim(8,27);ax.set_ylim(0,21)
ax.legend(frameon=False,loc="upper left");ax.grid(lw=0.3,color="0.85")
fig.tight_layout(pad=0.3);fig.savefig("fig_interaccion.pdf")
print(lo,hi)
