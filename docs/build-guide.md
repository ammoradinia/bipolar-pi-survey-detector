# Technical and Operational Build Guide: Survey Pulse-Induction (PI) Metal Detector with a Lightweight Learning Model

**Final version (consolidated after the four-layer simulations)** · December 2026

---

## 1. Summary and realistic expectations

This system is a bipolar pulse-induction (Bipolar PI) survey metal detector using one shared electronics unit and two coil configurations: a one-person version with a `0.6 × 0.6 m` coil and a two-person version with a `1.5 × 1.5 m` frame. Every reading is logged together with centimetre-level RTK position, coil angle and coil height, and the processing software computes a map of the area, horizontal coordinates, approximate depth with an error interval, and the probability that each target is metallic.

### Real performance ceiling (based on the layer-4 Monte Carlo survey simulation at 90% detection rate)

The figures in the table below are outputs of the full survey model (including electronics noise, walking vibration, height error, and a false-alarm rate below 1 alarm per 100 square metres):

| Test target | One-person (`0.6 × 0.6 m`) — typical / ideal conditions | Two-person (`1.5 × 1.5 m`) — typical / ideal conditions | Performance in highly mineralised soil or with surface iron scrap |
| :--- | :---: | :---: | :--- |
| **Compact 2–3 kg object** (copper sphere approx. 9 cm) | `0.7` to `1.0 m` | `1.1` to `1.6 m` | In highly mineralised soil falls to `0.3` to `0.5 m`; without the upper receiver, iron scrap reduces depth to `0.3 m` |
| **30 cm bronze plate** (horizontal, tilted up to 30 degrees) | `1.8` to `2.2 m` | `3.0` to `3.7 m` | In highly mineralised soil or with surface iron scrap (`0.2` pieces/m²) limited to `1.5` to `1.7 m` |
| **Compact 2 kg gold** | `0.5` to `0.9 m` | `0.9` to `1.4 m` | In highly mineralised or trashy soil below `0.3` to `0.5 m` |
| **Ferrous confirmation** (with optional `RM3100` gradiometer) | Up to approx. `0.5` to `1.0 m` | Same | Deeper targets require an industrial fluxgate magnetometer |
| **Any 2–5 kg object at 3–5 m depth** | Not possible | Not possible | Only very wide metal plates (such as a 30 cm plate or larger) in low-mineral soil reach depths above 3 m |

> **Definition of soil conditions in the table above:** "Ideal conditions" means low-mineral soil ($\Delta\chi = 10^{-5}\text{ SI}$), low ambient noise and no surface metal trash. "Typical conditions" means medium soil ($\Delta\chi = 10^{-4}\text{ SI}$) and rural ambient noise. A coil height of `10` to `20 cm` above ground is assumed.

* **Use:** the one-person version for fast searching, rough terrain and precise pinpointing; the two-person version for deep mapping and surface-contamination rejection within defined areas.
* **System output:** a coordinate map, and for each anomaly horizontal coordinates ($x, y$) with error below `15 cm` and depth ($z$) with error below `25 cm` down to `1 m` depth via dipole inversion. At shallow depth (`< 0.5 m`) with a strong signal, ferrous vs non-ferrous is also distinguished.
* **Limitations:** the system does not identify the exact metal type at depth (it does not distinguish copper, gold, silver or bronze from one another).
* **Parts cost:** for both coils with shared electronics and the upper receiver approx. **`£1,250` to `£2,200`**, and for building only one version approx. **`£950` to `£1,800`** (workshop tooling, if not already owned: `£400` to `£800`).
* **Build time:** `6` to `9` months for someone experienced in power and analogue electronics; `9` to `15` months starting from zero.

---

## 2. Safety and legal considerations

### Electrical safety and field work
* **High turn-off voltage:** when the coil current is cut, a voltage peak of `400` to `650 V` appears on the MOSFET drains and across the coil. The energy per pulse is low ($\frac{1}{2}LI^2$ approx. `14 mJ` one-person and `60 mJ` two-person), but enough for an electric shock, local burns and damage to measuring equipment.
* **Measuring equipment:** when working on the board, power it from battery only, and for measuring the MOSFET drains always use a `×100` high-voltage probe rated at least `1 kV` (a `×10` probe will be damaged).
* **Clamp capacitor safety:** the H-bridge and clamp sit in the head unit on the handle, and the backpack cable carries only `25.6 V` DC and data lines. The leads from the head unit to the coil must be insulated to at least `1 kV`. The `2.2 µF` clamp capacitor at `600 V` stores approx. `0.4 J` of energy; before opening the head-unit enclosure, check across the capacitor with a high-voltage probe to confirm the bleed resistor is working. After switching the device on, wait approx. **`2 seconds`** for the clamp voltage (recorded on ADC channel 4) to reach steady state.
* **Battery and protection:** shared `LiFePO4 25.6 V / 10 Ah` battery pack with internal BMS, `5 A` slow-blow fuse on the positive lead near the battery, wiring of at least `0.75 mm²` cross-section, and a dedicated lithium-iron-phosphate charger.
* **Medical implants:** people with a cardiac pacemaker or electronic implants must not approach the energised coil.
* **Excavation safety:** before any digging, check the area's underground utility maps and scan the spot with a cable locator (`CAT & Genny`). Dig test holes with a narrow hand auger, and do not enter deep pits without shored walls.
* **Carrying ergonomics:** the two-person frame weighs approx. `6` to `8 kg` and must be carried by two people with horizontal poles and shoulder straps. Rest every 30 minutes to avoid fatigue and coil-height oscillation.

### Legal requirements
* **UK (ownership and scheduled sites):** written permission from the landowner is mandatory. Using a metal detector on Scheduled Monuments without official consent is an offence under section 42 of the *Ancient Monuments and Archaeological Areas Act 1979*.
* **UK (Treasure Act 1996):** discovery of two or more prehistoric metal objects, or objects containing precious metal (more than 300 years old), must be reported within 14 days to the Finds Liaison Officer and the Coroner; failure to report carries a fine or up to 3 months' imprisonment.
* **Iran (Article 562 of the Islamic Penal Code):** any excavation or digging with the intent of obtaining historical-cultural property is prohibited and punishable by imprisonment and confiscation of the tools (including the metal detector); accidental finds must also be handed over to the Ministry of Cultural Heritage.

---

## 3. System architecture

The system consists of two separate parts:
1. **Field hardware unit (head unit and backpack):** the head unit is mounted in a plastic, non-metallic enclosure on the handle or pole extension (at least `60 cm` beyond the coil edge). This unit generates the bipolar pulse, nulls the direct coupling, provides low-noise preamplification, samples 24 logarithmic gates simultaneously from two receivers (lower and upper), and logs RTK, IMU and laser-altimeter data. The battery pack, DC-DC converter and electrolytic capacitor bank are placed in the operator's backpack to eliminate their magnetic and vibration effects.
2. **Processing and decision unit (laptop or phone):** receives the raw data via `microSD` card or wireless link and, after height correction, motion-noise removal and separation of the soil magnetic response (VRM), produces the anomaly map, depth and target classification.

Pulse timing is locked by a phase-locked loop (`PLL`) to the mains frequency (`50 Hz`), and in environments without power lines it switches automatically to the RTK receiver's precise `1PPS` reference.

---

## 4. Design specifications

| Parameter | One-person version | Two-person version | Engineering notes |
| :--- | :--- | :--- | :--- |
| **Transmitter frame** | `0.6 × 0.6 m`, pultruded fibreglass profile | `1.5 × 1.5 m`, fibreglass with cross-bracing | E-Glass profile and `POM/Delrin` polymer fittings with nylon screws (no metal or conductive carbon fibre anywhere). |
| **Transmitter winding** | 20 turns Litz wire (approx. `1 mm²` cross-section) | 10 turns Litz wire (approx. `2.5 mm²` cross-section) | Ready-made multi-strand Litz wire (e.g. `600 × 0.071 mm`) to eliminate eddy-current losses in the wire. |
| **TX inductance and resistance** | `L ≈ 770 µH`, `R ≈ 1.0 Ω` | `L ≈ 540 µH`, `R ≈ 0.6 Ω` | Coil time constant is `0.8` to `0.9 ms`; current reaches approx. 95% of steady state within the `2.5 ms` pulse. |
| **Main (lower) receiver coil** | `20 × 20 cm` concentric, approx. 40 turns thin Litz (`~0.9 mH`) | `40 × 40 cm` concentric, approx. 30 turns thin Litz (`~1.2 mH`) | Self-resonant frequency with total capacitance `~220 pF` is kept above `300 kHz` so settling is below `6 µs`. |
| **First nulling loop (Bucker 1)** | In the TX circuit, reversed and coaxial with RX: ~8 turns, `16 cm` side | In the TX circuit: ~3 turns, `32 cm` side (`2.8` turns with the second bucker present) | Removes direct TX coupling at turn-off (reduces induced voltage from `41–49 V` to below `1 V`) without attenuating the field of deep targets. |
| **Upper receiver and second bucker** | `20 × 20 cm` coil at `+40 cm` height; second bucker in TX: ~4 turns, `12 cm` side | `40 × 40 cm` coil at `+40 cm` height; second bucker in TX: ~4 turns, `24 cm` side | Lower-to-upper signal ratio for iron scrap at `20 cm` depth is approx. `8`, and for a target at `1.5 m` approx. `1.9`. |
| **Peak current and supply rail** | `6.9 A` on a `10 V` rail | `15.1 A` on a `15 V` rail (or `17.2 A` on a `17 V` rail) | Actual current of every pulse is measured on a shunt and each pulse's response is normalised by that pulse's current. |
| **Dipole moment ($N \cdot I \cdot A$)** | Approx. `43 A·m²` | Approx. `340 A·m²` (at `15.1 A`) | Provides high signal-to-noise ratio to overcome electronics and atmospheric noise. |
| **Pulse waveform** | `+2.5 ms` pulse, `17.5 ms` off, `-2.5 ms` pulse, `17.5 ms` off (`25 Hz` pulse pairs) | Same | Half-periods of exactly `20 ms` for full synchrony with `50 Hz` mains and offset/interference cancellation by half-period subtraction. |
| **Power switches and RCD clamp** | H-bridge with 4 SiC `1200 V` MOSFETs, series SiC diode on the rail, `2.2 µF / 1000 V` clamp capacitor and `500 kΩ` bleed resistor (`V_clamp ≈ 641 V`) | Same, with `120 kΩ` bleed resistor for the `15 V` rail (`V_clamp ≈ 621 V`) or `91 kΩ` for the `17 V` rail (`V_clamp ≈ 627 V`) | The series diode prevents current returning to the rail. The `2.2 µF` capacitor keeps clamp-voltage ripple below 40 volts. |
| **Transmitter damping** | Fixed `800 Ω` (`3 W`) resistor across the TX coil | Fixed `600 Ω` (`3 W`) resistor across the TX coil | Eliminates the `340 kHz` free oscillation of the coil and node parasitic capacitance within less than `4.5 µs` after the clamp ends. |
| **Current turn-off time ($t_{\text{off}}$)** | Approx. `7.3 µs` | Approx. `12.3 µs` | Equal to $L \cdot I / V_{\text{clamp}}$. |
| **Sampling window** | 24 logarithmic gates from `30 µs` to `15 ms` | 24 logarithmic gates from `40 µs` (or `30 µs` with 1% balance) to `15 ms` | Full coverage from fast shallow targets to very thick, deep targets (gate table in Appendix B). |
| **Preamplifier and input protection** | `10 Ω` series resistor, bidirectional `±10 V` clamp, differential switch `2 × ADG1419`, `AD8429` preamplifier (`1 nV/√Hz`) with gain `50`, and two output channels (`×50` and `×2500`) | Same (for both lower and upper receivers) | The `ADG1419` switch sits before the `AD8429` so its input is grounded at turn-off, protected from the `±1 V` differential limit. Coil DC reference is provided via a centre tap or two `10 kΩ` (`0.1%`) resistors. |
| **Analogue-to-digital converter (ADC)** | `AD7606C-16` (16-bit, `1 MSPS` simultaneous on 8 channels, `220 kHz` bandwidth mode) | Same | The `220 kHz` bandwidth reduces ADC filter settling time to `~8 µs`. A `250 kHz` RC anti-alias filter precedes the ADC. |
| **ADC channel assignment** | 1 and 2: lower receiver (`×50` and `×2500`); 3: TX current; 4: clamp voltage; 5: mains pickup coil; 6 and 7: upper receiver (`×50` and `×2500`); 8: spare | Same | Simultaneous recording of all signals with no phase delay between channels. |
| **Averaging and motion filter** | 10 pulses (5 pairs) with polynomial-nulling weights (`5` readings per second) | Same | Complete removal of motion voltage up to degree 6. Pulses with atmospheric spikes (`> 5 × MAD`) are discarded and weights recomputed for the remaining 9 pulses. |
| **Navigation and altimetry** | Single-antenna `RTK GNSS` receiver, six-axis `IMU` and outdoor laser altimeter | Same | RTK track data and IMU gyroscope are fused to model the Earth-flux vector; the RTK antenna is mounted on a `2 m` non-metallic mast with no metal base. |
| **Survey line spacing** | `25 cm` | `75 cm` for general mapping; `50 cm` for detail | Guarantees several lines cross every anomaly for dipole-inversion convergence. |
| **Power consumption and battery life** | Approx. `11 W` (~`20 hours` continuous operation on a `25.6 V / 10 Ah` battery) | Approx. `27 W` on the `15 V` rail (~`8 hours`) or `34 W` on the `17 V` rail (~`7 hours`) | Allowing for 92% DC-DC converter efficiency and digital electronics power. |

---

## 5. Complete bill of materials (BOM)

### A) Shared electronics and sensors (`~£550` to `£1,050`)

| Part | Specification and suggested model | Qty | Approx. price (£) |
| :--- | :--- | :---: | :---: |
| **Microcontroller** | `NUCLEO-H743ZI2` board (`STM32H743`) for the bench + final custom board | 1 | 25 to 35 |
| **Simultaneous ADC** | `AD7606C-16` chip; ready-made `EVAL-AD7606C16FMCZ` evaluation board for bench testing | 1 | 35 to 85 |
| **Instrumentation amplifier** | `AD8429` (for lower receiver, upper receiver + 1 spare) | 3 | 12 to 25 |
| **Receiver input switch** | `ADG1419` (SPDT; each differential receiver needs 2 + 1 spare) | 5 | 20 to 35 |
| **Second gain stage and ADC buffer** | Dual-channel low-noise op-amp (e.g. `OPA2211` or `AD8676`) | 2 | 8 to 15 |
| **Upper receiver coil and second bucker** | Thin Litz wire, `40 cm` non-metallic stand, transmitter Litz wire for the second bucker and input-protection parts | 1 set | 25 to 50 |
| **Precision passive parts** | `0.1%` resistors, `±10 V` clamp, current shunt, `250 kHz` RC filter, clamp-voltage divider | 1 set | 10 to 15 |
| **Low-noise analogue supply** | Isolated DC-DC converter + low-noise LDO linear regulators | 1 set | 20 to 35 |
| **Printed circuit board (PCB)** | 4-layer board (JLCPCB / PCBWay) over 2 to 3 revisions | 1 batch | 40 to 120 |
| **Motion sensor (IMU)** | `ICM-42688-P` (six-axis, no magnetometer, mounted on the coil frame) | 1 | 10 to 20 |
| **Laser altimeter (ToF)** | `Benewake TF02-Pro` (tolerant to `100 klux` direct sunlight, pole-mounted with IMU angle correction) or `VL53L8CX` with a sunshade | 1 | 80 to 130 |
| **Precision RTK positioning** | `SparkFun GPS-RTK-SMA Kit` (`ZED-F9P`) with multi-band antenna and non-metallic mounting plate | 1 | 250 to 500 |
| **Logging and wireless** | `microSD` module + `ESP32` module (Bluetooth/Wi-Fi link to phone) | 1 | 20 |
| **Mains phase lock** | Small pickup coil + comparator | 1 | 5 |
| **Enclosures and cabling** | Waterproof plastic head-unit enclosure, shielded backpack cable, locking connectors and `1 kV`-insulated wire | 1 set | 50 to 80 |

### B) Power transmitter and supply (`~£320` to `£480`)

| Part | Specification and suggested model | Qty | Approx. price (£) |
| :--- | :--- | :---: | :---: |
| **SiC power MOSFET (`1200 V`)** | `C3M0075120K` (`75 mΩ`, 4-pin package with Kelvin source) | 4 | 66 |
| **Isolated gate driver** | `UCC21520` (or ready-made `UCC21520EVM-286` board for the bench-test phase) | 2 | 10 to 30 |
| **Isolated driver supplies** | `MGJ2D121505SC` converters (`+15 V / -5 V` output, `5.2 kV` isolation) | 3 | 20 to 25 |
| **Rail series diode and RCD clamp** | SiC diode `C4D10120A` (`1200 V`), film capacitor `2.2 µF / 1000 V`, `10 W` bleed resistor (`91–120 kΩ` and `500 kΩ`), `800 V` protective TVS string | 1 set | 35 to 55 |
| **Transmitter damping resistor** | Series high-voltage resistors (`600 Ω` and `800 Ω`, minimum `3 W` rating) | 1 set | 5 to 10 |
| **Backpack supply converter** | Adjustable `5–20 V` buck converter with soft-start (or industrial `Mean Well DDR-120B-12` module with inrush-limiting NTC thermistor) + `12 V` rail | 1 | 35 to 55 |
| **Backpack capacitor bank** | `20,000 µF / 25 V` low-ESR in the backpack + local film capacitor before the series diode in the head unit | 1 set | 20 to 30 |
| **Battery and charger** | `LiFePO4 25.6 V / 10 Ah` battery pack with BMS, `5 A` slow-blow fuse and dedicated charger | 1 | 120 to 200 |

### C) Coil kits and test equipment (`~£380` to `£670`)

| Section | Details | One-person (£) | Two-person (£) |
| :--- | :--- | :---: | :---: |
| **Transmitter and bucker Litz wire** | Ready-made Litz wire (`~60 m` of `1 mm²` for one-person; `~70 m` of `2.5 mm²` for two-person) | 40 to 90 | 80 to 180 |
| **Receiver Litz wire** | Thin Litz wire for the main receiver | 10 | 15 |
| **Non-metallic structure and fittings** | Pultruded fibreglass profile, `POM/Delrin` fittings, nylon screws, epoxy, slotted electrostatic shield and carrying poles | 70 to 120 | 115 to 220 |
| **Test-garden equipment** | Hand soil auger (`Auger 120 mm`), fabric bags, nylon rope and standard metal targets (copper, iron, aluminium, brass and a `30 cm` plate) | 85 to 165 (shared) | — |
| **Optional modules** | Magnetic gradiometer (`2 × RM3100` on a `70 cm` mast) or horizontal `X/Y` receiver coils | — | 40 to 100 |

---

## 6. Laboratory tools and software required

| Tool / software | Minimum specification | Use | Cost (£) |
| :--- | :--- | :--- | :---: |
| **Digital oscilloscope** | 2 or 4 channels, minimum `50 MHz` | Inspecting the turn-off waveform, setting critical damping and receiver settling time | 250 to 400 |
| **High-voltage probe** | `×100` ratio, rated at least `1 kV` | Safe measurement of MOSFET drain voltage and the `600 V` clamp | 30 to 60 |
| **LCR meter** | Suitable accuracy in the `µH` to `mH` range | Precise adjustment of coil inductances | 20 to 50 |
| **Laboratory power supply** | `0–30 V` with current limiting | Safe circuit bring-up in initial tests | 50 to 100 |
| **Multimeter and soldering tools** | `True RMS` multimeter, temperature-controlled iron and hot-air station | SMD assembly and general testing | 70 to 170 |
| **Mechanical tools** | Saw, drill, cable-lug press | Building fibreglass frames and handles | 30 to 80 |
| **Engineering software** | `KiCad`, `LTspice`, `STM32CubeIDE`, `Python` (`scipy`, `scikit-learn`), `QGIS`, `Git` | PCB design, simulation, firmware, data processing and mapping | Free |

---

## 7. Phased build steps (with a pass criterion for each phase)

1. **Phase 0: Circuit simulation (`3` to `4` weeks):** modelling the H-bridge with real components in `LTspice` and computing nulling-loop geometry with the Biot–Savart law in `Python`. *Pass criterion:* turn-off time below `15 µs`, clamp voltage between `550` and `650 V`, drain voltage below `700 V`, and transmitter oscillation settling below `1 V` in under `5 µs`.
2. **Phase 1: Single-polarity transmitter and bench receiver (`6` to `8` weeks):** building one bridge leg with the one-person coil and connecting the receiver (`AD8429` and `AD7606C-16` in `220 kHz` mode). *Pass criterion:* unsaturated reading of the low-gain channel from `30 µs` and the high-gain channel from `200 µs`, and clear distinction between copper and iron curves.
3. **Phase 2: Bipolar H-bridge and mains synchronisation (`4` to `6` weeks):** completing the H-bridge with isolated drivers (`+15/-5 V`) and implementing phase lock to `50 Hz` mains and the `1PPS` reference. *Pass criterion:* at least 10× reduction of `50 Hz` interference after half-period subtraction.
4. **Phase 3: Building frames and coils (`6` to `10` weeks):** assembling the fibreglass frame, winding with Litz, installing lower and upper receivers (`+40 cm`) and iteratively adjusting the two nulling loops to minimise the turn-off transient. Installing the RTK antenna on a `2 m` non-metallic mast. *Pass criterion:* 10-minute thermal drift below half the signal of the smallest test target, and insensitivity to mechanical shocks to the frame.
5. **Phase 4: Microcontroller firmware (`6` to `8` weeks, in parallel with phases 2 and 3):** reading the `AD7606C-16` over the 8-line serial interface (`DOUTA` to `DOUTH` with a `25–32 MHz` clock), binning into 24 gates, half-period subtraction, per-pulse current normalisation and synchronisation of RTK, IMU and altimeter data. *Pass criterion:* continuous logging of a test survey with no lost samples.
6. **Phase 5: Motion-noise calibration (`2` to `3` weeks):** back-and-forth survey over empty ground with deliberate coil shaking to train the physical Earth-flux-vector model (based on IMU quaternion and the WMM model) and test the 10-pulse filter. *Pass criterion:* at least 3× motion-noise reduction in both survey directions.
7. **Phase 6: Processing and inversion software in Python (`6` to `8` weeks):** implementing height correction, data gridding and simultaneous dipole inversion with the periodic soil VRM model (comparing sphere and horizontal-plate models). *Pass criterion:* horizontal coordinate error below `15 cm` and depth error below `25 cm` down to `1 m` in the test garden.
8. **Phase 7: Building and calibrating the two-person version (`4` to `6` weeks):** building the `1.5 × 1.5 m` frame with the `+40 cm` upper receiver and repeating phases 3 to 6.
9. **Phase 8 (optional): Advanced upgrades:** adding horizontal `X` and `Y` coils for higher accuracy on targets between lines, a dual pulse-length mode (`2.5 ms` and `0.5 ms`) for strongly magnetic soils, and raising the clamp voltage to `800 V`.

---

## 8. Lightweight AI layer

The learning model does not increase the device's physical depth; within the receivable-signal range it raises decision accuracy and removes geological and trash errors:
1. **Physical preprocessing:** half-period subtraction, current normalisation, gain-channel merging, 10-pulse motion-removal filter and instantaneous height correction.
2. **Feature extraction:** the 24 time gates, apparent time constant ($\tau$), degree of fit to the periodic soil VRM curve, lower-to-upper receiver signal ratio, and dipole-inversion output parameters.
3. **Local background model (unsupervised):** training an `Isolation Forest` or `Gaussian Mixture` on 5 to 10 minutes of empty-ground survey at the same site to compute a soil-inconsistency score.
4. **Depth estimation:** correcting the systematic dipole-inversion error with Bayesian regression trained on test-garden data, reporting a confidence interval.
5. **Final classification:** a `HistGradientBoosting` model classifying anomalies into four groups: "compact metal object", "geological anomaly", "surface scrap metal" and "uncertain".

---

## 9. Field testing and acceptance criteria

Before operational use, both versions must be evaluated in three stages: **air test** (checking the $1/z^6$ fall-off law), **test garden** (holes dug with a `120 mm` auger and backfilled with compacted soil from the same spot at depths of `0.2` to `1.5 m`, plus an empty control hole) and **blind test** (`20` to `30` targets at unknown depths).

| Acceptance criterion | One-person version | Two-person version |
| :--- | :---: | :---: |
| **Detection of the 30 cm plate** | At least 90% at `0.8 m` depth | At least 90% at `1.2 m` depth |
| **Detection of the 9 cm copper sphere** | At least 90% at `0.5 m` depth | At least 90% at `0.9 m` depth |
| **False-alarm rate on the control hole and empty ground** | Below 1 per `100 m²` | Same |
| **Horizontal coordinate error** | Below `15 cm` | Same |
| **Depth error to 1 metre (RMS)** | Below `25 cm` | Same |
| **Ferrous/non-ferrous discrimination to 0.5 m** | At least 80% accuracy | Same |
| **Baseline drift over 10 minutes** | Below half the signal of the smallest test target | Same |

---

## 10. Comparison with existing commercial systems

| Feature | This build: one-person (`0.6 m`) | This build: two-person (`1.5 m`) | Lorenz Deepmax Z2 (`1.5 m`) | Geonics EM61-MK2 | Fisher Gemini-3 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Technology and gate count** | Bipolar `2.5 ms` pulse, 24 time gates | Bipolar `2.5 ms` pulse, 24 time gates + upper receiver | Non-motion pulse, single delay | Time-domain (TDEM), 4 time gates | Continuous wave (VLF), analogue |
| **Depth, compact 3 kg object** (typical / ideal) | `0.7` / `1.0 m` | `1.1` / `1.6 m` | Approx. `1.0` to `1.5 m` | Approx. `1.2` to `1.6 m` | Approx. `0.8` to `1.0 m` |
| **Depth, 30 cm plate** (typical / ideal) | `1.8` / `2.2 m` | `3.0` / `3.7 m` | Approx. `2.0` to `3.0 m` | More than `3.0 m` | Approx. `1.0` to `1.5 m` |
| **Surface-trash rejection** | Good (with upper receiver) | Very good (with `+40 cm` upper receiver) | Poor with the large frame | Excellent (with `+30 cm` Focusing coil) | Poor |
| **Mapping and depth estimation** | Centimetre RTK + 3D inversion with error interval | Centimetre RTK + 3D inversion with error interval | Simple GPS + 2D map | RTK/DGPS + UXO modelling | None |
| **Mechanical stability** | Depends on fibreglass frame build quality | Depends on fibreglass frame build quality | Industrial (aluminium chassis) | Industrial (wheeled cart) | Medium |
| **Approx. cost** | `£950` to `£1,800` | Both versions together: `£1,250` to `£2,200` | `$7,500` to `$8,600` | `$25,000` to `$35,000` | Approx. `$900` |

*(Comparison note: the depths stated for this build are based on the layer-4 Monte Carlo simulation output in medium and low-mineral soils; in highly mineralised soil or with surface iron scrap, the 30 cm plate depth falls to the `1.5` to `1.7 m` range.)*

---

## Appendices

### A. Key design and processing formulas

* **Small-target signal at depth $z$ below the transmitter centre:**
  $$V(z) \propto \alpha \, \frac{N I a^2}{(a^2 + z^2)^{3/2}} \cdot \frac{N_{\text{rx}} A_{\text{rx}}}{z^3}$$
* **Excitation factor of a pulse of length $T$ for a target with time constant $\tau$:**
  $$A(T) = 1 - e^{-T/\tau}$$
* **Current turn-off time ($t_{\text{off}}$) and transmitter dipole moment ($M$):**
  $$t_{\text{off}} \approx \frac{L I}{V_{\text{clamp}}}, \qquad M = N I A$$
* **Equilibrium RCD clamp voltage at pulse rate $f = 50\text{ Hz}$ and bleed resistance $R$:**
  $$V_{\text{clamp}} \approx \sqrt{f \cdot \tfrac{1}{2} L I^2 \cdot R}$$
* **Soil viscous magnetic response (VRM) to the periodic bipolar pulse train:**
  $$V_{\text{VRM}}(t) \propto \sum_{k \ge 0} (-1)^k \left[ \frac{1}{t + kP} - \frac{1}{t + kP + T} \right]$$
* **Objective function for simultaneous soil-and-target fitting at each point (with measured variance $\sigma_i^2$ per gate):**
  $$\min_{c_s, c_t, \tau} \sum_i \frac{\left( V_i - c_s V_{\text{VRM}}(t_i) - c_t H(t_i; \tau) \right)^2}{\sigma_i^2}$$

### B. The 24 logarithmic gates (microseconds after pulse turn-off)

```csv
gate,start_us,end_us,center_us
1,30,39,34
2,39,50,44
3,50,65,57
4,65,85,74
5,85,109,96
6,109,142,125
7,142,184,161
8,184,238,209
9,238,308,271
10,308,400,351
11,400,518,455
12,518,671,589
13,671,869,764
14,869,1126,989
15,1126,1459,1282
16,1459,1890,1660
17,1890,2448,2151
18,2448,3172,2787
19,3172,4110,3611
20,4110,5324,4678
21,5324,6898,6060
22,6898,8937,7851
23,8937,11578,10172
24,11578,15000,13178
```

### C. Logged data file structure (CSV)

```csv
time_ms,coil,sync,rtk_fix,lat,lon,x_m,y_m,height_m,gyro_x,gyro_y,gyro_z,roll_deg,pitch_deg,yaw_deg,g01,g02,g03,g04,g05,g06,g07,g08,g09,g10,g11,g12,g13,g14,g15,g16,g17,g18,g19,g20,g21,g22,g23,g24,u01,u02,u03,u04,u05,u06,u07,u08,u09,u10,u11,u12,u13,u14,u15,u16,u17,u18,u19,u20,u21,u22,u23,u24,temp_c,vbat_v,i_peak_a,v_clamp_v,sat_flag,mode,label
```

* `g01` to `g24`: main (lower) receiver gates after half-period subtraction and current normalisation.
* `u01` to `u24`: upper receiver gates (`+40 cm`) for distinguishing shallow from deep targets.
* `sat_flag`: 2-bit saturation flag of the first stage (`AD8429`); bit 0 for the lower receiver and bit 1 for the upper receiver.
* `sync`: synchronisation source (`mains` or `pps`). `mode`: logging state (`survey`, `static`, `zero`).

### D. Final pass-criterion checklist

- [ ] **Phase 0:** current turn-off time below `15 µs`, clamp voltage between `550` and `650 V` and drain voltage below `700 V` in simulation
- [ ] **Phase 1:** unsaturated operation of the low-gain channel from `30 µs` and the high-gain channel from `200 µs`, and copper/iron curve distinction
- [ ] **Phase 2:** at least 10× reduction of `50 Hz` interference after half-period subtraction
- [ ] **Phase 3:** baseline drift over 10 minutes below half the signal of the smallest test target
- [ ] **Phase 4:** continuous logging with no sample loss and precise sensor synchronisation
- [ ] **Phase 5:** at least 3× reduction of walking motion noise after IMU-model compensation
- [ ] **Phase 6:** horizontal coordinate error below `15 cm` and depth error below `25 cm` down to `1 m` in the test garden
- [ ] **Phase 7:** passing all of the above criteria for the two-person frame (`1.5 × 1.5 m`) with the upper receiver
- [ ] **Final test:** meeting all acceptance-table criteria in the blind test for both versions
