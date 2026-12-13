# Bipolar PI Survey Metal Detector

An open design for a bipolar pulse-induction (PI) survey metal detector with
centimetre-level RTK positioning, dual receivers and a lightweight learning
model for anomaly classification. One shared electronics unit drives two coil
configurations: a one-person `0.6 × 0.6 m` frame and a two-person
`1.5 × 1.5 m` frame.

**Author:** Abdollah Moradinia

**Status: design and simulation stage.** The system has been designed and
simulated in four layers (see below); it has **not yet been built or tested
on hardware**. All performance figures are simulation outputs, not measured
results. The build guide includes a phased build plan with a pass criterion
for each phase, plus air-test, test-garden and blind-test acceptance criteria
that must be met before operational use.

## Realistic performance (simulation, 90% detection rate)

From the layer-4 Monte Carlo survey model, including electronics noise,
walking vibration, height error and a false-alarm rate below 1 per 100 m².
"Ideal" = low-mineral soil (Δχ = 10⁻⁵ SI), low ambient noise, no surface
trash. "Typical" = medium soil (Δχ = 10⁻⁴ SI), rural ambient noise. Coil
height 10–20 cm.

| Test target | One-person `0.6 × 0.6 m` (typical / ideal) | Two-person `1.5 × 1.5 m` (typical / ideal) |
| :--- | :---: | :---: |
| Compact 2–3 kg object (~9 cm copper sphere) | 0.7 / 1.0 m | 1.1 / 1.6 m |
| 30 cm bronze plate (horizontal, tilt ≤ 30°) | 1.8 / 2.2 m | 3.0 / 3.7 m |
| Compact 2 kg gold | 0.5 / 0.9 m | 0.9 / 1.4 m |
| Any 2–5 kg object at 3–5 m | Not possible | Not possible |

In highly mineralised soil or with surface iron scrap these depths fall
substantially (e.g. the 30 cm plate to 1.5–1.7 m; a compact object to
0.3–0.5 m). The system does **not** identify the exact metal type at depth
(copper vs gold vs silver vs bronze); at shallow depth (< 0.5 m) with a
strong signal it distinguishes ferrous from non-ferrous. Per-anomaly output:
horizontal coordinates (error < 15 cm) and depth (error < 25 cm to 1 m) via
dipole inversion, with an error interval.

Estimated parts cost: £1,250–£2,200 for both coils with shared electronics
and the upper receiver; £950–£1,800 for one version. Build time: 6–9 months
with power/analogue electronics experience, 9–15 months from zero.

## Repository contents

- [`docs/build-guide.md`](docs/build-guide.md) — full technical and
  operational build guide (English): realistic performance, safety and legal
  requirements, system architecture, design specifications, complete bill of
  materials, lab tools, phased build steps with pass criteria, the
  lightweight AI layer, field-test acceptance criteria, comparison with
  commercial systems, and appendices (key formulas, the 24 logarithmic gates,
  logged-data CSV structure, final checklist).
- [`docs/build-guide.fa.md`](docs/build-guide.fa.md) — the original Persian
  build guide, unchanged.
- [`simulation/`](simulation/) — the simulation layers behind the design
  (see below).

## Simulation layers

All simulations read [`simulation/params.json`](simulation/params.json), the
single source of truth for design parameters (SI units).

- **Layer 1 — TX/RX circuits.**
  [`layer1_tx.py`](simulation/layer1_tx.py): transmitter pulse with capacitor
  bank droop, turn-off into the RCD clamp, free ringing of coil + node
  capacitance with/without damping, clamp start-up over many cycles.
  [`layer1_rx.py`](simulation/layer1_rx.py): receiver-coil transient during
  TX turn-off and ringing. Results:
  [`layer1_results.json`](simulation/layer1_results.json),
  [`layer1b_results.json`](simulation/layer1b_results.json).
- **Layer 2 — coupling and metal targets.**
  [`layer2_coupling.py`](simulation/layer2_coupling.py): Biot–Savart /
  Neumann mutual coupling of the square loops.
  [`layer2_metal.py`](simulation/layer2_metal.py): bucker (nulling-loop)
  tolerance and metal objects near the coil.
  [`soil_height.py`](simulation/soil_height.py): first-order (Born)
  reference for relative soil (VRM half-space) response vs coil height and
  the periodic bipolar waveform time factor — the reference the layer-3
  cross-check is compared against
  ([`layer3_reference.json`](simulation/layer3_reference.json)). Results:
  [`layer2_results.json`](simulation/layer2_results.json),
  [`layer2b_results.json`](simulation/layer2b_results.json).
- **Layer 3 — independent SimPEG cross-check.**
  [`simulation/layer3/`](simulation/layer3/) contains the summary and CSV
  outputs of an independent finite-volume check (SimPEG 0.26.0) of (A) the
  magnetically viscous soil response vs gate and coil height and (B) two
  buried targets (3 kg copper sphere, 30 cm bronze disk) on the coil axis,
  for both configurations. Headline checks: soil height-dependence agrees
  with the layer-2 reference within 3.3% (one-person) / 2.4% (two-person);
  the gate-shape factor differs by up to ~11% at late gates, traced to the
  reference using a square-pulse approximation vs the brief's
  exponential-rise waveform; early gates of the sphere response are not
  fully mesh-converged (−15.5% at gate 1 with halved cells, +0.12% at
  gate 24). See [`simulation/layer3/summary.md`](simulation/layer3/summary.md)
  for conventions, methods, run times and deviations.
- **Layer 4 — Monte Carlo survey simulation** (detection-rate and
  false-alarm figures quoted above): described in the build guide; scripts
  not included in this repository yet.

## Safety and legal notice (summary)

Full details are in section 2 of the build guide. In brief:

- **High voltage:** coil turn-off produces 400–650 V peaks. Power the board
  from battery only when probing; use a ×100 probe rated ≥ 1 kV. The clamp
  capacitor stores ~0.4 J — verify discharge before opening the head unit.
  People with pacemakers or electronic implants must not approach the
  energised coil.
- **UK:** written landowner permission is mandatory. Metal detecting on
  Scheduled Monuments without official consent is an offence (Ancient
  Monuments and Archaeological Areas Act 1979, s.42). Finds covered by the
  Treasure Act 1996 must be reported within 14 days to the Finds Liaison
  Officer and the Coroner.
- **Iran:** excavation in search of historical-cultural property is
  prohibited under Article 562 of the Islamic Penal Code, punishable by
  imprisonment and confiscation of equipment; accidental finds must be
  handed to the Ministry of Cultural Heritage.

Check the law where you are before building or using this device. Nothing in
this repository is legal advice.

## Licence

This project is licensed under the GNU General Public License v3.0 — see
[`LICENSE`](LICENSE). Derivative works must remain open source under the
same licence.
