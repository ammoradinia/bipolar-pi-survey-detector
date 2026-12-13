"""Layer 2b: bucker tolerance and metal objects near the coil (geometry factor B_tx.B_rx).
Run after layer2_coupling.py (same folder)."""
import json, numpy as np, io, contextlib, sys, importlib.util, os
here=os.path.dirname(os.path.abspath(__file__))
sys.argv=['x',os.path.join(here,'params.json')]
with contextlib.redirect_stdout(io.StringIO()):
    spec=importlib.util.spec_from_file_location('l2',os.path.join(here,'layer2_coupling.py')); l2=importlib.util.module_from_spec(spec); spec.loader.exec_module(l2)
square,mutual,Bfield,P=l2.square,l2.mutual,l2.Bfield,l2.P
out={}
for cfg,(Nb,s) in {'two_person':(3,0.317),'one_person':(8,0.156)}.items():
    c=P[cfg]; TX=square(c['tx_side_m']); RX=square(c['rx_side_m'])
    M1=mutual(TX,RX)*c['tx_turns']
    r_side=(mutual(square(s+0.001),RX)*Nb-M1)/M1
    r_lat=(mutual(square(s,cx=0.002),RX)*Nb-M1)/M1
    print(f"\n=== {cfg} bucker {Nb}x{s*100:.1f}cm: residual for +1 mm side {r_side*100:+.2f}%, 2 mm lateral offset {r_lat*100:+.3f}%")
    h=c['coil_height_m']
    tx=lambda p: Bfield(TX,p)*c['tx_turns'] - Bfield(square(s),p)*Nb
    rx=lambda p: Bfield(RX,p)*c['rx_turns']
    def G(p):
        p=np.atleast_2d(p); return np.sum(tx(p)*rx(p),axis=1)
    depth = 1.2 if cfg=='two_person' else 0.8
    Gt=G(np.array([0,0,-(h+depth)]))[0]
    a_t=0.043
    def rep(name,p,ps,a):
        g=G(p)[0]; gs=G(ps)[0]
        o=dict(geom=g/Gt, rel=(a/a_t)**3*g/Gt, sway=(a/a_t)**3*(gs-g)/Gt)
        print(f"   {name}: geometry {o['geom']:+.2f}, ~{o['rel']:+.3f} of target, sway/flex {o['sway']:+.4f} of target")
        return o
    head=np.array([c['tx_side_m']/2+0.6,0,0.0 if cfg=='two_person' else 0.25])
    o={'antenna_1m':rep('antenna 1 m mast, 2 cm sway',np.array([0,0,1.0]),np.array([0.02,0,1.0]),0.025),
       'antenna_2m':rep('antenna 2 m mast, 4 cm sway',np.array([0,0,2.0]),np.array([0.04,0,2.0]),0.025),
       'head_unit':rep('head unit 60 cm beyond edge, 3 mm flex',head,head+np.array([0,0,0.003]),0.02)}
    out[cfg]=dict(bucker_turns=Nb,bucker_side_m=s,resid_per_mm_side=r_side,resid_2mm_lateral=r_lat,objects=o)
json.dump(out,open(os.path.join(here,'layer2b_results.json'),'w'),indent=1)
