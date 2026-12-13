"""Layer 1b: receiver coil transient during TX turn-off and ringing.
RX coil (L,R) with induced emf e = -M_res dI_tx/dt, loaded by C_rx, damping resistor and a
bidirectional clamp (threshold V_th through series R_s) on the coil side of the open switch."""
import json, numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent
from scipy.integrate import solve_ivp
P=json.load(open(BASE / 'params.json')); com=P['common']
L2=json.load(open(BASE / 'layer2_results.json'))
L1=json.load(open(BASE / 'layer1_results.json'))

def sim(cfg, k_res, Vth, Rs=10.0, Rd_tx=None, Vcl=600.0):
    c=P[cfg]; Ltx,Rtx,Cn=c['tx_L_H'],c['tx_R_ohm'],c['tx_node_C_F']; Rd=c['tx_damp_ohm'] if Rd_tx is None else Rd_tx
    Lr,Rr,Cr,Rdr=c['rx_L_H'],c['rx_R_ohm'],c['rx_C_F'],c['rx_damp_ohm']
    M=L2[cfg]['M_uH']*1e-6*k_res; I0=c['I_peak_A']
    toff=Ltx*I0/(Vcl+1.5)
    def icl(v): return np.sign(v)*max(0.0,abs(v)-Vth)/Rs
    # state: i_tx, v_tx, i_r, v_r
    def f(t,x):
        itx,vtx,ir,vr=x
        if t<toff:                      # clamp phase: coil voltage fixed
            vt=-(Vcl+1.5); ditx=(vt-Rtx*itx)/Ltx; dvtx=0.0
        else:
            ditx=(vtx-Rtx*itx)/Ltx; dvtx=(-itx-vtx/Rd)/Cn
        e=-M*ditx
        dir_=(e-Rr*ir-vr)/Lr
        dvr=(ir-vr/Rdr-icl(vr))/Cr
        return [ditx,dvtx,dir_,dvr]
    x0=[I0,-(Vcl+1.5),0.0,0.0]
    tend=toff+2e-3
    s=solve_ivp(f,(0,tend),x0,method='Radau',max_step=2e-8,rtol=1e-7,atol=[1e-6,1e-3,1e-9,1e-9],
                t_eval=np.concatenate([np.linspace(0,toff+60e-6,6000),np.linspace(toff+60e-6,tend,4000)[1:]]))
    t=s.t-toff; vr=s.y[3]; ir=s.y[2]
    icl_pk=max(abs(icl(v)) for v in vr)
    def settle(th):
        above=np.where(np.abs(vr)>th)[0]
        if len(above)==0: return 0.0
        last=above[-1]
        return t[last]*1e6 if last<len(t)-1 else float('inf')
    return dict(cfg=cfg,k_res=k_res,Vth=Vth,toff_us=toff*1e6,vr_peak=float(np.max(np.abs(vr))),
                clamp_I_peak=float(icl_pk), ir_peak=float(np.max(np.abs(ir))),
                settle_1mV_us=settle(1e-3), settle_10uV_us=settle(1e-5), settle_1uV_us=settle(1e-6))

rows=[]
for cfg in ['two_person','one_person']:
    for k in (1.0,0.05,0.01):
        for Vth in (0.7,10.0):
            r=sim(cfg,k,Vth); rows.append(r)
            print(f"{cfg:10s} residual {k*100:5.0f}%  clamp {Vth:4.1f} V : RX peak {r['vr_peak']:6.2f} V, clamp I {r['clamp_I_peak']*1e3:7.1f} mA, "
                  f"coil I {r['ir_peak']*1e3:6.1f} mA | settle after turn-off end: 1 mV {r['settle_1mV_us']:7.1f} us, 10 uV {r['settle_10uV_us']:7.1f} us, 1 uV {r['settle_1uV_us']:7.1f} us")
r=sim('two_person',0.01,10.0,Rd_tx=np.inf)
print(f"two_person, 1% residual, NO TX damping: RX settle 10 uV {r['settle_10uV_us']} us, 1 uV {r['settle_1uV_us']} us (TX keeps ringing)")
rows.append(dict(r,note='no TX damping'))
json.dump(rows,open(BASE / 'layer1b_results.json','w'),indent=1)
