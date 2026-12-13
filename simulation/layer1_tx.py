"""Layer 1: TX circuit. Pulse with bank droop, turn-off into RCD clamp, free ringing of
coil + node capacitance with/without damping resistor, clamp start-up over many cycles.
Simplifications: ideal switches, body diodes + clamp diode lumped as ideal clamp at V_cl+Vf,
node capacitance linear, buck = current-limited source charging the bank between pulses."""
import json, numpy as np, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
P=json.load(open(BASE / 'params.json')); com=P['common']

def run(cfg, Ccl=None, Rbl=None, Rd=None, Cn=None, Vset=None, ncyc=120, verbose=False):
    c=P[cfg]; L=c['tx_L_H']; Rc=c['tx_R_ohm']
    Ccl=Ccl or com['clamp_C_F']; Rbl=Rbl or c['clamp_bleed_ohm']
    Rd=c['tx_damp_ohm'] if Rd is None else Rd; Cn=Cn or c['tx_node_C_F']; Vset=Vset or c['rail_V']
    Rpath=2*com['mosfet_Rds_ohm']+com['shunt_ohm']+com['cable_ohm']+Rc
    Vf0,Rdio=com['series_diode_Vf0_V'],com['series_diode_Rd_ohm']; Vfc=com['clamp_diode_Vf_V']
    Cb=com['bank_C_F']; Ilim=com['buck_current_limit_A']
    Vb=Vset; Vcl=Vset-2*Vf0      # clamp cap precharged from rail at power-on
    T=com['pulse_s']; Th=com['half_period_s']
    hist=[]
    for k in range(ncyc):
        # ---- pulse phase (dt = 1 us) ----
        i=0.0; dt=1e-6
        for n in range(int(T/dt)):
            vd=Vf0+Rdio*i if i>0 else 0
            di=(Vb-vd-i*Rpath)/L
            ib=min(Ilim, max(0,(Vset-Vb)*50))   # buck recharges bank
            Vb+= (ib-i)*dt/Cb
            i+=di*dt
        Ipk=i; Vb_end=Vb
        # ---- turn-off: clamp phase (coil voltage held at -(Vcl+Vfc)) ----
        t=0.0; dtc=2e-9; E0=0.5*L*i*i
        while True:
            v=-(Vcl+Vfc)
            icl=i+v/Rd if np.isfinite(Rd) else i        # current into clamp
            if icl<=0: break
            i+= (v-Rc*i)/L*dtc
            Vcl+= icl*dtc/Ccl - Vcl/(Rbl*Ccl)*dtc
            t+=dtc
            if t>2e-3: break
        toff=t; Vpk=Vcl
        # ---- free ringing: L, Rc, Cn, Rd ----
        vv=v; ii=i; dtr=2e-9; tr=0.0; t_settle=None; amp_10us=None
        while tr<200e-6:
            def f(x):
                vv_,ii_=x
                dv=(-ii_-(vv_/Rd if np.isfinite(Rd) else 0))/Cn
                di_=(vv_-Rc*ii_)/L
                return np.array([dv,di_])
            x=np.array([vv,ii])
            k1=f(x);k2=f(x+dtr/2*k1);k3=f(x+dtr/2*k2);k4=f(x+dtr*k3)
            x=x+dtr/6*(k1+2*k2+2*k3+k4); vv,ii=x; tr+=dtr
            if t_settle is None and abs(vv)<1.0:
                # require it stays below: check envelope later crudely
                t_settle=tr
            if amp_10us is None and tr>=10e-6: amp_10us=abs(vv)
            if t_settle is not None and tr>t_settle+3e-6: break
            if not np.isfinite(Rd) and tr>60e-6: break
        if not np.isfinite(Rd):
            # undamped: envelope decay from coil resistance only
            Q=np.sqrt(L/Cn)/Rc; tau_env=2*L/Rc
            t_settle=tau_env*np.log(Vcl/1.0)
        # ---- rest of half period: bleed ----
        trest=Th-T-toff
        Vcl=max(Vset-2*Vf0, Vcl*np.exp(-trest/(Rbl*Ccl)))
        # bank recharge
        Vb=min(Vset, Vb+Ilim*trest/Cb)
        hist.append(dict(cycle=k,Ipk=Ipk,Vbank_end=Vb_end,toff_us=toff*1e6,Vclamp_pk=Vpk,
                         Vclamp_start_next=Vcl,settle_us=t_settle*1e6 if t_settle else None,E_mJ=E0*1e3))
    return hist

def summarize(name,h):
    s=h[-1]; first=h[0]
    # startup: cycles until toff within 5% of steady
    ss=s['toff_us']; n=next(k for k,x in enumerate(h) if abs(x['toff_us']-ss)/ss<0.05)
    print(f"{name}: I_end={s['Ipk']:.2f} A, bank at end {s['Vbank_end']:.2f} V, toff={s['toff_us']:.1f} us, clamp peak={s['Vclamp_pk']:.0f} V "
          f"(starts next pulse at {s['Vclamp_start_next']:.0f} V), ringing <1 V after {s['settle_us']:.1f} us; "
          f"first pulse toff {first['toff_us']:.0f} us; steady after {n} half-periods = {n*0.02:.2f} s")
    return dict(I_end=s['Ipk'],toff_us=s['toff_us'],Vclamp_pk=s['Vclamp_pk'],Vclamp_min=s['Vclamp_start_next'],settle_us=s['settle_us'],startup_s=n*0.02,first_toff_us=first['toff_us'])

if __name__=='__main__':
    R={}
    R['two_base']=summarize('TWO 2.2uF/120k/Rd600',run('two_person'))
    R['two_15V']=summarize('TWO rail 15 V',run('two_person',Vset=15.0,ncyc=60))
    R['two_47nF']=summarize('TWO 47 nF (critique)',run('two_person',Ccl=47e-9,ncyc=40))
    R['two_noRd']=summarize('TWO no damping resistor',run('two_person',Rd=np.inf,ncyc=60))
    for cn in (2e-10,8e-10):
        R[f'two_Cn{int(cn*1e12)}']=summarize(f'TWO node C {cn*1e12:.0f} pF',run('two_person',Cn=cn,ncyc=60))
    R['one_base']=summarize('ONE 2.2uF/500k/Rd800',run('one_person',ncyc=200))
    R['one_47nF']=summarize('ONE 47 nF (critique)',run('one_person',Ccl=47e-9,ncyc=40))
    json.dump(R,open(BASE / 'layer1_results.json','w'),indent=1)
