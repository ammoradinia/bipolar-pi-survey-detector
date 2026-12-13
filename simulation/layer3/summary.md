# Layer 3 SimPEG cross-check — summary

## Conventions

- Response reported: vertical dB/dt (T/s) at a point receiver on the coil axis at coil height (not voltage; multiply by RX turns x RX area for volts). Signed as computed (negative during off-time decay).
- Gate response evaluated at geometric gate centre (not averaged over the gate).
- t=0 at end of turn-off. Periodic response sum_{k=0..9} (-1)^k R_single(t+k*20 ms).
- Waveform: exponential rise normalised so I0 is current at end of 2.5 ms pulse, then linear turn-off ramp.
- DISCREPANCY (not silently resolved): brief waveform table one_person I0 = 6.9 A; params.json one_person I_peak_A = 6.0 A. Brief value 6.9 A used.

## Versions

```
simpeg 0.26.0
discretize 0.13.0
numpy 2.4.6
```

## Part A checks

- one_person: check 1 (gate factor vs 1/t, at reference height) max difference = 11.003 %; check 2 (gate 5 rel. vs height) max difference = 3.317 %.
  rel_soil ours: [1.382  1.     0.6569 0.4226 0.2763 0.1861 0.093 ]
- two_person: check 1 (gate factor vs 1/t, at reference height) max difference = 10.412 %; check 2 (gate 5 rel. vs height) max difference = 2.445 %.
  rel_soil ours: [1.3242 1.2464 1.1326 1.     0.864  0.7355 0.5209]
- Note: check 1 reference factor is reproduced within ~1.4 % by a square 2.5 ms pulse; with the brief's exponential-rise + ramp waveform the late gates differ more (see max % above). Physics was not changed to match.
- Part A method: Simulation1DLayered semi-analytic half-space (sigma=0.01 S/m + log-uniform VRM together, chi_inf=0), step-off response on 1500-point log grid 1 us-0.3 s convolved with brief waveform. Spot-check against 3D VRM simulation (Simulation3DLogUniform, 0.05 m core cells): one_person gate 5 at 0.10 m agreed within 0.01 %. Inductive soil contribution is included; alone it is ~1.7 % of total at gate 1 (two_person), ~0.4 % at gate 5, negligible later.

## Part B

- Sphere tau fit gates 15-24 at 1.0 m (one_person): 4.019 ms (reference 13.7 ms). Diagnostic late-time (20-100 ms) single-pulse fit: 14.046 ms. Gates 15-24 span 1.28-13.18 ms where higher sphere modes (tau_n = tau_1/n^2) still contribute, so the gates-15-24 fit is expected below tau_1.
- Sphere tau fit gates 15-24 at 1.0 m (two_person): 4.019 ms (reference 13.7 ms). Diagnostic late-time (20-100 ms) single-pulse fit: 14.048 ms. Gates 15-24 span 1.28-13.18 ms where higher sphere modes (tau_n = tau_1/n^2) still contribute, so the gates-15-24 fit is expected below tau_1.
- Mesh check (two_person, sphere, 1.0 m, fine cells halved): gate 1 -15.47 %, gate 12 -2.19 %, gate 24 +0.12 % change in periodic response.
- Early gates are not fully mesh-converged for the sphere (diffusion length at gate 1 ~0.7 mm, below 1.25 mm fine cell); gate 12 within ~2 %, gate 24 converged. Disk spot-check with halved fine cells: gate 1 -2.9 %, later gates <0.6 %.
- Part B mesh: CylindricalMesh axisymmetric, r to ~4.2 m, z -4 m to +1 m. Fine cells near target: sphere dr=dz=1.25 mm (r<0.08 m, z within +-0.08 m of centre); disk dr=2.5 mm (r<0.2 m), dz=1 mm (z within +-12 mm). Ground 0.01 S/m, air 1e-8 S/m, VRM off (target only).
- Time steps: 50 us x50 (rise), ramp/10 x10 (turn-off), 2 us x15, doubling blocks x18 up to 512 us, then 1.024 ms x200 (to ~223 ms); 419 steps. Response at gate centres by log-log interpolation of node values.

## Run times

- Part A: 2.8 s
- Part B: 445.6 s
- Mesh check: 66.0 s

## API adaptations / deviations

- Passing the piecewise waveform directly to Simulation1DLayered took >4 min for one configuration locally (killed); explicit convolution of the step-off response used instead (linear system, same physics).
- Part B uses Simulation3DElectricField (EB formulation, required for cylindrical symmetry). Simulation3DMagneticFluxDensity gave 'RuntimeError: Factor is exactly singular' at dt=8.192 ms and exploding values at dt>=~1 ms with air sigma=1e-8; dt capped at 1.024 ms.
- Simulation clock starts at t=0 in SimPEG, so waveform is shifted to start at t=0 (pulse start) internally; reported times are relative to end of turn-off.
- No physical parameter changed. All depths run (no reduction).
