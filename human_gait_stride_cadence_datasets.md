# Human gait datasets with stride length and cadence variation

This note summarizes public human gait biomechanics datasets that are useful for studying variation in stride/step length, cadence/step frequency, walking speed, and related kinematics.

## Summary

| Priority | Dataset | Best use | Variation | Data types |
|---|---|---|---|---|
| 1 | van der Zee et al. 2022 | Direct step length/cadence/width effects | Speed, step length, step frequency, step width | C3D, MAT, inverse dynamics |
| 2 | Bacek et al. 2024 | Cadence effects with and without knee constraint | 3 speeds x 5 step frequencies | Kinematics, GRF, EMG, metabolic |
| 3 | Schreiber & Moissenet 2019 | Overground gait at speed/cadence bins | 5 speed conditions, metronome for C1-C3 | Full-body C3D, GRF, EMG |
| 4 | Moreira et al. 2021 | Controlled-speed lower-limb gait | 7 walking speeds | C3D, MAT, ASCII, EMG |
| 5 | Fukuchi et al. 2018 WBDS | Age/environment/speed reference | Overground/treadmill, multiple speeds | C3D, TXT, Visual3D files |
| 6 | Reznick et al. 2021 | Speed, incline, acceleration, transitions | Speed, slope, stairs, transitions | Kinematics, kinetics |
| 7 | Wang et al. 2025 | Step-width effects | 6 step-width conditions, walk/run | C3D, GRF |

## 1. van der Zee et al. 2022

**Paper:** A biomechanics dataset of healthy human walking at various speeds, step lengths and step widths  
**Link:** https://www.nature.com/articles/s41597-022-01817-1  
**Data:** Figshare, linked from the paper

This is the best match when the research question is about the relationship between step length, cadence/step frequency, step width, and biomechanics.

Key points:

- 10 healthy young adults.
- Instrumented split-belt treadmill.
- 33 controlled walking conditions.
- Speed range: 0.7-2.0 m/s.
- Step length range: 0.5-1.1 m.
- Step width range: 0-0.4 m.
- Step frequency varied relative to each participant's preferred value.
- Speed was controlled by treadmill belt speed.
- Step frequency was controlled with an audio cue.
- Step length was manipulated via speed / step frequency.
- Includes raw C3D, Visual3D CMO, exported MAT, and selected five-stride data.

Strengths:

- Direct manipulation of step length and step frequency.
- Best dataset for step length-cadence manifolds.
- Includes inverse dynamics: joint positions, angles, torques, powers, intersegmental forces.

Limitations:

- Small sample size.
- Young healthy adults only.
- Treadmill walking, not overground walking.
- Variable step width trials have force-separation issues for inverse dynamics.

## 2. Bacek et al. 2024

**Paper:** A biomechanics and energetics dataset of neurotypical adults walking with and without kinematic constraints  
**Link:** https://www.nature.com/articles/s41597-024-03444-4

This is the strongest candidate for explicitly studying cadence/step frequency effects.

Key points:

- 21 neurotypical young adults.
- Dual-belt instrumented treadmill.
- Free walking and constrained walking.
- Constraint: left knee fully extended using a passive orthosis.
- Speeds: 0.4, 0.8, and 1.1 m/s.
- Five step frequencies per speed.
- Step frequencies span -10% to +20% of preferred cadence.
- Total: 30 test conditions.
- Includes lower-limb kinematics, GRF, EMG, and metabolic cost.

Strengths:

- Cadence is a primary controlled variable.
- Includes metabolic cost, useful for optimization questions.
- Includes an internal constraint condition, useful for impairment-like gait adaptation.

Limitations:

- Treadmill protocol.
- Step length is mostly induced by speed and step frequency rather than independently prescribed.

## 3. Schreiber & Moissenet 2019

**Paper:** A multimodal dataset of human gait at different walking speeds established on injury-free adult participants  
**Link:** https://www.nature.com/articles/s41597-019-0124-4  
**Data DOI:** https://doi.org/10.6084/m9.figshare.7734767

This is useful for overground speed/cadence variation, but cadence and step length must be derived from C3D events and markers.

Key points:

- 50 healthy adults.
- 10 m straight level overground walkway.
- Barefoot walking.
- Five speed conditions:
  - C1: 0-0.4 m/s
  - C2: 0.4-0.8 m/s
  - C3: 0.8-1.2 m/s
  - C4: self-selected usual speed
  - C5: self-selected fast speed
- C1-C3 were induced by metronome cadence.
- C4-C5 were self-selected.
- Full-body 52-marker set.
- GRF, force moments, and right-leg EMG.
- Data stored as C3D files.

Local note:

- Downloaded under `/home/geon/schreiber-2019-gait/data`.
- Processing code cloned under `/home/geon/schreiber-2019-gait/CGA_Rehazenter_Toolbox`.
- Derived step length/cadence figures are under `/home/geon/schreiber-2019-gait/outputs/step_length_cadence`.

Derived event-based summary from local C3D processing:

| Condition | Mean cadence (steps/min) | Mean step length (m) |
|---|---:|---:|
| C1 | 41.85 | 0.404 |
| C2 | 71.67 | 0.499 |
| C3 | 99.94 | 0.577 |
| C4 | 107.81 | 0.621 |
| C5 | 127.93 | 0.720 |

Strengths:

- Overground walking.
- Larger subject sample than many biomechanics datasets.
- Full-body kinematics plus GRF and EMG.

Limitations:

- Step length is not directly controlled.
- Exact metronome BPM values are not provided.
- C1-C3 are speed bins, so discontinuities between bins are expected.

## 4. Moreira et al. 2021

**Paper:** Lower limb kinematic, kinetic, and EMG data from young healthy humans during walking at controlled speeds  
**Link:** https://www.nature.com/articles/s41597-021-00881-3

Good candidate for lower-limb kinematics across many controlled walking speeds.

Key points:

- 16 healthy young participants.
- 10 m flat overground walkway.
- Seven controlled speeds:
  - 1.0 km/h
  - 1.5 km/h
  - 2.0 km/h
  - 2.5 km/h
  - 3.0 km/h
  - 3.5 km/h
  - 4.0 km/h
- 1120 trials.
- Provides raw and processed data.
- Formats: ASCII, C3D, MAT.
- Includes 3D marker trajectories, GRF, force plate moments, CoP, joint angles, torques, and EMG.
- Processed data are gait-cycle-normalized to 1001 samples.

Strengths:

- Seven speed levels, including very slow walking.
- Multiple data formats.
- Includes EMG.
- Good for speed-dependent reference trajectories.

Limitations:

- Step length/cadence are not independent experimental factors.
- Lower-limb focused rather than full-body.

## 5. Fukuchi et al. 2018 WBDS

**Paper:** A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals  
**Link:** https://bmclab.pesquisa.ufabc.edu.br/datasets/wbds/  
**Paper DOI:** https://doi.org/10.7717/peerj.4640

Good reference dataset when age, environment, and speed matter.

Key points:

- 42 healthy volunteers.
- 24 young adults and 18 older adults.
- Overground and treadmill walking.
- Range of gait speeds.
- Pelvis and lower-extremity kinematics and kinetics.
- Raw and processed data in C3D and TXT.
- Metadata XLS, Visual3D model MDH, and Visual3D pipeline V3S provided.

Strengths:

- Includes both overground and treadmill walking.
- Includes young and older adults.
- Good reference for age/environment effects.

Limitations:

- Step length/cadence are outcomes rather than direct controls.
- Less targeted to stride-cadence manipulation than van der Zee or Bacek.

## 6. Reznick et al. 2021

**Paper:** Lower-limb kinematics and kinetics during continuously varying human locomotion  
**Link:** https://www.nature.com/articles/s41597-021-01057-9

Useful when the goal is to model locomotion across speeds, inclines, accelerations, and transitions.

Key points:

- 10 able-bodied participants.
- Walking speeds: 0.8, 1.0, 1.2 m/s.
- Inclines: 0, +/-5, +/-10 degrees.
- Running speeds: 1.8, 2.0, 2.2, 2.4 m/s.
- Includes acceleration/deceleration walking and running.
- Includes stair ascent/descent and transitions.
- Includes sit-stand, walk-run, and walk-stairs transitions.
- Vicon motion capture; Bertec treadmill for applicable tasks.

Strengths:

- Broad locomotion-mode diversity.
- Good for interpolation across speed and slope.
- Includes transitions, not only steady state.

Limitations:

- Not designed around direct stride length/cadence manipulation.
- Smaller participant count.

## 7. Wang et al. 2025

**Paper:** Dataset of walking and running biomechanics with different step widths across different speeds  
**Link:** https://www.nature.com/articles/s41597-025-05113-6

Useful for step-width effects rather than cadence effects.

Key points:

- 13 healthy young males.
- Walking and running.
- Walking at preferred speed.
- Running at 3.0 and 3.7 m/s.
- Six step-width conditions:
  - preferred width
  - reduced by 13% leg length
  - reduced by 6.5% leg length
  - increased by 6.5% leg length
  - increased by 13% leg length
  - increased by 25% leg length
- Raw C3D marker trajectories and GRF.

Strengths:

- Directly manipulates step width.
- Includes walking and running.

Limitations:

- Step length/cadence are not the main manipulations.
- Young males only.

## Recommendation by research goal

Use **van der Zee et al. 2022** if the target is:

- step length vs cadence relationship
- speed/step-frequency decomposition
- controlled treadmill biomechanics
- joint moment/power changes with gait parameters

Use **Bacek et al. 2024** if the target is:

- cadence/step-frequency perturbation
- energetics of cadence changes
- gait adaptation under knee range-of-motion constraint

Use **Schreiber & Moissenet 2019** if the target is:

- overground walking across clinically meaningful speed bins
- full-body kinematics plus EMG
- deriving cadence and step length from raw C3D events

Use **Moreira et al. 2021** if the target is:

- lower-limb kinematics/kinetics/EMG across seven controlled speeds
- very slow to normal-speed walking

Use **Fukuchi et al. 2018 WBDS** if the target is:

- age effects
- overground vs treadmill comparison
- healthy reference data

Use **Reznick et al. 2021** if the target is:

- speed and slope interpolation
- locomotion transitions
- prosthesis/exoskeleton control reference trajectories

Use **Wang et al. 2025** if the target is:

- step width effects
- walking/running comparison under spatial foot-placement constraints

