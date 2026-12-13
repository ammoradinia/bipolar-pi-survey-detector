"""Reference for layer 3: relative soil (VRM half-space) response vs coil height, first-order
(Born) approximation: response ~ integral over half-space of B_tx . B_rx. Loops replaced by
equal-area circles (elliptic-integral fields). Also the time factor of the periodic bipolar waveform."""
import json, numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent
from scipy.special import ellipk, ellipe
P=json.load(open(BASE / 'params.json'))
mu0=4e-7*np.pi
def loopB(a, rho, z):
    # field of unit-current circular loop radius a at origin, point (rho, z)
    rho=np.maximum(rho,1e-9)
    k2=4*a*rho/((a+rho)**2+z**2); K=ellipk(k2); E=ellipe(k2)
    den=np.sqrt((a+rho)**2+z**2)
    Bz=mu0/(2*np.pi)/den*(K+(a**2-rho**2-z**2)/((a-rho)**2+z**2)*E)
    Br=mu0/(2*np.pi)*z/(rho*den)*(-K+(a**2+rho**2+z**2)/((a-rho)**2+z**2)*E)
    return Br,Bz
out={}
for cfg in ['one_person','two_person']:
    c=P[cfg]; at=c['tx_side_m']/np.sqrt(np.pi); ar=c['rx_side_m']/np.sqrt(np.pi)
    hs=np.array([0.05,0.10,0.15,0.20,0.25,0.30,0.40])
    vals=[]
    for h in hs:
        rho=np.concatenate([np.linspace(0.002,3*at,1500),np.linspace(3*at,30*at,600)[1:]])
        z=-(h+np.concatenate([np.linspace(0,3*at,1200),np.linspace(3*at,30*at,600)[1:]]))
        R,Z=np.meshgrid(rho,z)
        Brt,Bzt=loopB(at,R,Z); Brr,Bzr=loopB(ar,R,Z)
        integrand=(Brt*Brr+Bzt*Bzr)*2*np.pi*R
        vals.append(np.trapezoid(np.trapezoid(integrand,rho,axis=1),z))
    vals=np.abs(np.array(vals)); rel=vals/vals[np.argmin(abs(hs-c['coil_height_m']))]
    h0=c['coil_height_m']; i0=np.argmin(abs(hs-h0))
    slope=(np.log(vals[i0+1])-np.log(vals[i0-1]))/(hs[i0+1]-hs[i0-1])/100   # per cm
    print(f"{cfg}: soil response vs height {dict(zip((hs*100).astype(int).tolist(),np.round(rel,3).tolist()))}; at {h0*100:.0f} cm: {slope*100:+.1f}% per cm")
    # target sensitivity per cm at reference depth (dipole far field ~ r^-6)
    depth=1.2 if cfg=='two_person' else 0.8
    print(f"   compare: deep target at {depth} m changes ~{-6/(depth+h0):.1f}%... per m -> {-600/(depth+h0)/100:.1f}% per cm")
    out[cfg]=dict(heights_cm=(hs*100).tolist(),rel_soil=rel.tolist(),soil_pct_per_cm=slope*100)
# periodic bipolar VRM time factor relative to 1/t at gate centres
g=np.array(P['common']['gates_us'])*1e-6; tc=np.sqrt(g[:,0]*g[:,1])
T=P['common']['pulse_s']; Pp=P['common']['half_period_s']
def vrm(t):
    return sum((-1)**k*(1/(t+k*Pp)-1/(t+k*Pp+T)) for k in range(400))
out['vrm_gate_factor_vs_1_over_t']=dict(zip([f"{x*1e6:.0f}" for x in tc],np.round(vrm(tc)*tc,4).tolist()))
print("VRM periodic/(1/t) at gate centres:",out['vrm_gate_factor_vs_1_over_t'])
json.dump(out,open(BASE / 'layer3_reference.json','w'),indent=1)
