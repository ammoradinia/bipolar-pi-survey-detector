"""Layer 2: Biot-Savart / Neumann coupling of square loops. Reads params.json."""
import json, numpy as np, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
mu0 = 4e-7*np.pi
P = json.load(open(sys.argv[1] if len(sys.argv)>1 else BASE / 'params.json'))

def square(side, z=0.0, n=240, cx=0.0, cy=0.0):
    h = side/2
    corners = np.array([[h,h],[-h,h],[-h,-h],[h,-h],[h,h]])
    pts=[]
    for a,b in zip(corners[:-1],corners[1:]):
        t=np.linspace(0,1,n,endpoint=False)[:,None]
        pts.append(a+(b-a)*t)
    p=np.vstack(pts); p=np.column_stack([p[:,0]+cx,p[:,1]+cy,np.full(len(p),z)])
    p2=np.roll(p,-1,axis=0)
    mid=(p+p2)/2; dl=p2-p
    return mid, dl

def mutual(l1, l2):
    m1,d1=l1; m2,d2=l2
    out=0.0
    for i in range(0,len(m1),200):
        r=np.linalg.norm(m1[i:i+200,None,:]-m2[None,:,:],axis=2)
        out+=np.sum((d1[i:i+200]@d2.T)/r)
    return mu0/(4*np.pi)*out

def Bfield(loop, pts):
    m,d=loop
    B=np.zeros((len(pts),3))
    for k in range(len(pts)):
        r=pts[k]-m; rn=np.linalg.norm(r,axis=1)[:,None]
        B[k]=mu0/(4*np.pi)*np.sum(np.cross(d,r)/rn**3,axis=0)
    return B

res={}
for cfg in ['one_person','two_person']:
    c=P[cfg]; com=P['common']
    TX=square(c['tx_side_m']); RX=square(c['rx_side_m'])
    Ntx,Nrx=c['tx_turns'],c['rx_turns']
    M1=mutual(TX,RX)               # per turn-pair
    M=M1*Ntx*Nrx
    dIdt=600/c['tx_L_H']           # during clamp at 600 V
    e_unbucked=M*dIdt
    print(f"\n=== {cfg} ===")
    print(f"M_tx_rx = {M*1e6:.1f} uH ; RX emf during turn-off (unbucked) = {e_unbucked:.1f} V")
    # bucker sweep: coplanar concentric square in TX circuit, reversed
    rows=[]
    for b in np.array([0.08,0.10,0.12,0.15,0.18,0.25,0.30])*(c['rx_side_m']/0.4):
        if abs(b-c['rx_side_m'])<0.02: continue
        Bk=square(b)
        Mb1=mutual(Bk,RX)                    # per turn pair bucker-RX
        Nb=M1*Ntx/Mb1                         # turns needed for null (continuous)
        # target-field reduction on axis at depth d below coil (moment approx)
        rows.append((b,Nb))
    print("bucker side (m) -> turns needed for null (coplanar, concentric, in TX circuit):")
    for b,Nb in rows: print(f"   {b*100:5.1f} cm : {Nb:6.1f} turns")
    # pick practical: integer turns, then find side giving null by bisection
    choice=None
    for Nb in [2,3,4,5,6,8]:
        lo,hi=0.03,c['rx_side_m']*0.85
        f=lambda s: mutual(square(s),RX)*Nb - M1*Ntx
        if f(lo)*f(hi)>0: continue
        for _ in range(30):
            mid=(lo+hi)/2
            if f(lo)*f(mid)<=0: hi=mid
            else: lo=mid
        s=(lo+hi)/2
        # sensitivity: raise bucker by 1 mm
        Bk_up=square(s,z=0.001)
        resid_1mm=(mutual(Bk_up,RX)*Nb - M1*Ntx)/(M1*Ntx)
        # effect on deep target excitation: Bz on axis at depths
        pts=np.array([[0,0,-(c['coil_height_m']+d)] for d in (0.5,1.0,1.5)])
        Btx=Bfield(TX,pts)[:,2]*Ntx; Bbk=Bfield(square(s),pts)[:,2]*Nb
        loss=Bbk/Btx
        print(f"  {Nb} turns: side {s*100:.1f} cm; residual per +1 mm height {resid_1mm*100:+.2f}% ; TX field loss at 0.5/1.0/1.5 m depth: {loss[0]*100:.1f}/{loss[1]*100:.1f}/{loss[2]*100:.1f} %")
        if choice is None and s>0.05: choice=(Nb,s,loss.tolist(),resid_1mm)
    # critique bucker: 12x12 cm, 8-10 turns, at centre, in TX circuit
    for Nb in (8,10):
        Mb=mutual(square(0.12),RX)*Nb
        print(f"  critique bucker 12x12 cm x{Nb}: cancels {Mb/(M1*Ntx)*100:.0f}% of TX coupling")
    res[cfg]=dict(M_uH=M*1e6, e_unbucked_V=e_unbucked, bucker=choice)
json.dump(res,open(BASE / 'layer2_results.json','w'),indent=1)
