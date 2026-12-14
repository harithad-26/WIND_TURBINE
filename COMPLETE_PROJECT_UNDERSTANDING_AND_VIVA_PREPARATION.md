# WINDGUARD AI — Complete Project Understanding, ML Analysis, Technical Audit & Final Semester Viva Preparation Guide

**Project Title:** WINDGUARD AI — AI-Based Predictive Maintenance of Wind Turbines Using SCADA Data  
**Role:** Team Leader (Final Year Engineering Project — Team: Haritha D, Lekha C, Komeshwari M; Guide: Dr. N. Vadivelan)  
**Verified Against:** Workspace source code in [src/](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/), Streamlit app [app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py), Phase 2–4 artifacts in `analysis_data/`, reference PDFs in `literaturepaper/`, slide deck (`Final_Review_(1).pptx`), project report [WIND_TURBINE_CONDITION_MONITORING_PROJECT_REPORT.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/WIND_TURBINE_CONDITION_MONITORING_PROJECT_REPORT.md), and paper draft [ieee_conference_paper.html](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/ieee_conference_paper.html).

> **CRITICAL VIVA RULE — READ FIRST:**  
> Several earlier documents in this folder (`WIND_TURBINE_CONDITION_MONITORING_PROJECT_REPORT.md`, `FINAL_SEMESTER_PROJECT_DEFENSE_AND_JURY_DOSSIER.md`, `PROJECT_DEFENSE_AND_JURY_GUIDE.md`, and even parts of `ieee_conference_paper.html`) contain **outdated, mismatched, or overstated numbers** (for example, citing `0.845` ROC-AUC when the actual benchmark and dashboard show **`0.7909`**, claiming SHAP values or `.pkl` files exist when they do not, or claiming Wind Farm B data exists). **This guide teaches you the exact verified truth from your actual code and data**, and flags every contradiction in **Part 15** so a strict examiner cannot trap you.

---

# PART 1: UNDERSTAND THE COMPLETE PROJECT

### 1. What exactly is our project?
* **Simple Language:** WINDGUARD AI is a software system that watches wind turbine sensor logs (temperature, wind speed, power, rotor speed, etc.), learns what a **healthy** turbine looks like under different weather and power loads, and flags periods where the turbine is behaving unusually compared to its own healthy baseline — while pointing to which mechanical subsystem is deviating most.
* **Technical Explanation:** It is a **multivariate Normal Behaviour Modelling (NBM)** and **residual-based anomaly detection and component attribution pipeline** built on 10-minute Supervisory Control and Data Acquisition (SCADA) telemetry from five onshore wind turbines (`A0`, `A10`, `A11`, `A13`, `A21`) in Zenodo Wind Farm A, evaluated via **21 Leave-One-Event-Out (LOEO-CV)** folds and visualized through a 9-page Streamlit dashboard ([app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py)).

### 2. What real-world problem are we solving?
* **Simple Language:** A wind turbine is like a power plant perched 100 meters in the air. If a gearbox or generator bearing breaks unexpectedly, you have to rent a giant crane, wait weeks for parts, and lose electricity revenue. Traditional alarms only ring when a sensor crosses a fixed number (like `80 °C`), which either misses problems in cold weather or creates annoying false alarms in hot summer weather.
* **Technical Explanation:** We solve **condition-dependent thermal and operational anomaly detection** under shifting meteorological and load regimes. Because internal component temperatures depend nonlinearly/linearly on ambient temperature, wind speed, and generated electrical power ($I^2R$ and friction losses), static univariate limits suffer from severe operating-point confounding, high false alarm rates, and late detection of incipient degradation.

### 3. Why is predictive maintenance required in wind turbines?
* **Simple Language:** Wind turbines run continuously in harsh wind, rain, heat, and cold, and are expensive to reach and repair. Fixing things **after** they break (reactive maintenance) is extremely costly; servicing on a rigid calendar even when healthy (scheduled/preventive maintenance) wastes money; **predictive/condition-based maintenance** lets engineers inspect only when sensor behaviour starts drifting abnormally.
* **Technical Explanation:** Operations and Maintenance (O&M) accounts for a major fraction of wind farm lifecycle cost (literature cited in our project PDFs estimates ~10–15% of onshore wind farm revenue in Wang et al. [2022] and up to 35% of overall project costs in Rama et al. [2024]). Unexpected faults in high-capital assemblies — Gearbox (`3` logged raw events / `2` independent in Wind Farm A), Generator Bearing (`2` events), Hydraulic pitch group (`6` events), and HV Transformer (`1` event) — drive long downtime and emergency component replacement.

### 4. What is SCADA data?
* **Simple Language:** SCADA (**Supervisory Control and Data Acquisition**) is the turbine's built-in "flight recorder" or telemetry computer that automatically reads and logs all sensors every 10 minutes.
* **Technical Explanation:** Commercial wind turbines record operational measurements from internal PLCs and environmental sensors into tabular time-series logs via SCADA infrastructure. In our dataset ([feature_description.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/feature_description.csv)), **54 base physical signals** are expanded with 10-minute window statistics (`_avg`, `_max`, `_min`, `_std`) into **81 sensor columns** plus metadata (`time_stamp`, `asset_id`, `status_type_id`, etc.). Importantly, **every turbine already has SCADA hardware** — unlike high-frequency vibration CMS systems ($15k–$25k extra hardware per turbine), SCADA analytics uses zero extra sensors.

### 5. What information does a wind turbine generate?
In **our actual Zenodo Wind Farm A dataset** ([feature_description.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/feature_description.csv) & [phase2_understanding_report.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/phase2_understanding_report.md)):
* **Environmental / Wind:** Ambient temperature (`sensor_0_avg`, °C), wind speed (`wind_speed_3_avg/max/min/std`, `wind_speed_4_avg`, m/s), absolute/relative wind direction (`sensor_1_avg`, `sensor_2_avg`, °).
* **Aerodynamic & Mechanical:** Blade pitch angle (`sensor_5_avg/max/min/std`, °), rotor speed (`sensor_52_avg/max/min/std`, rpm), generator speed (`sensor_18_avg/max/min/std`, rpm), nacelle direction (`sensor_42_avg`, °).
* **Subsystems & Cooling Temperatures (°C):** Gearbox HSS bearing (`sensor_11_avg`), gearbox sump oil (`sensor_12_avg`), generator DE & NDE bearings (`sensor_13_avg`, `sensor_14_avg`), 3-phase stator windings (`sensor_15/16/17_avg`), split-ring chamber (`sensor_19_avg`), busbar (`sensor_20_avg`), IGBT inverter drivers (`sensor_21_avg`, `sensor_35/36/37_avg`), choke coils/VCP/VCS cooling (`sensor_8/9/10_avg`), HV transformer L1/L2/L3 (`sensor_38/39/40_avg`), hydraulic group oil (`sensor_41_avg`), nacelle/hub controller/nose cone (`sensor_43_avg`, `sensor_6/7_avg`, `sensor_53_avg`).
* **Electrical / Power:** Grid active power (`power_29_avg`, `power_30_avg` normalized), reactive power (`reactive_power_27/28`, `sensor_31`), 3-phase currents (`sensor_23/24/25_avg`, A), 3-phase voltages (`sensor_32/33/34_avg`, V), grid frequency (`sensor_26_avg`, Hz), energy counters (`sensor_44`–`sensor_51`, Wh/VArh; where `sensor_46` and `sensor_49` are constant `0.0`).
* **Crucial Absence:** There are **NO vibration, accelerometer, acoustic, or hydraulic pressure sensors** in this dataset.

### 6. Why do we use 10-minute interval SCADA observations?
* **Simple Language:** Saving sensor readings every millisecond would create terabytes of data. So wind farm SCADA computers summarize each 10-minute chunk into its average, minimum, maximum, and standard deviation.
* **Technical Explanation:** Ten-minute averaging is the **IEC 61400-12 / industrial SCADA standard** for utility wind farms. It smooths out instantaneous turbulent wind gusts (high-frequency aerodynamic noise) while preserving **slow thermal dynamics and electro-mechanical efficiency trends**, keeping two years of 5-turbine telemetry manageable (`425,023` unique observations across 22 months).

### 7. What are the limitations of conventional threshold-based monitoring?
* **Simple Language:** A fixed rule like "Alert if bearing temp > 75 °C" fails in both directions: on a 40 °C summer day at full wind, a healthy bearing might hit 76 °C (false alarm); on a 5 °C winter night at low wind, a damaged bearing overheating from 20 °C to 65 °C stays silent until severe damage occurs (missed fault).
* **Technical Explanation:** Conventional thresholds treat each channel as an independent stationary variable $y > T_{\max}$, ignoring the strong **conditional dependence** $E[y \mid X]$ on ambient temperature $T_{\text{amb}}$, wind speed $v$, power $P$, and rotational speed $\omega$. They also miss multivariate correlation breakdowns where two correlated temperatures (e.g., Drive-End vs Non-Drive-End bearing) diverge from each other without hitting absolute ceilings.

### 8. How does our machine learning approach improve condition monitoring?
* **Simple Language:** Instead of memorizing "bad numbers," our ML model learns the **healthy recipe** for how warm every part should be given today's weather and power output. If the model expects `38 °C` gearbox bearing rise and the sensor reads `55 °C`, we immediately catch that `+17 °C` gap even if `55 °C` looks fine on paper.
* **Technical Explanation:**
  1. Removes ambient/load confounding via **Normal Behaviour Modelling** ($\hat{y}_i = f_i(X)$) and **ambient-subtracted targets** ($\Delta T = T_{\text{comp}} - T_{\text{amb}}$).
  2. Standardizes residuals across heterogeneous sensors using training-set residual Z-scores ($Z_i = (r_i - \mu_{\text{train},i}) / \sigma_{\text{train},i}$).
  3. Requires **zero failure examples during training** (one-class healthy baseline fitting on `status_type_id == 0`), so unseen degradation modes still produce large residuals.
  4. Pinpoints which of the **7 subsystem groups** drives the deviation (attribution) rather than issuing an unexplainable binary siren.

### 9. What is the input to our project?
* **Raw Input:** 22 semicolon-separated SCADA CSV files (`datasets/0.csv` to `92.csv`, total `1,196,747` raw event-window rows, ~766 MB), plus event ground-truth log [event_info.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/event_info.csv) and sensor catalog [feature_description.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/feature_description.csv).
* **ML Model Input (per timestamp $t$):** An **8-dimensional conditioning vector $X(t) \in \mathbb{R}^8$**: `sensor_0_avg`, `wind_speed_3_avg`, `sensor_5_avg`, `sensor_18_avg`, `power_30_avg`, `sensor_52_avg`, `op_power_bin`, `op_wind_bin`.

### 10. What is the final output?
1. **Event-level anomaly score** (using `event_p95_score`, `event_median_score`, or `persistence_score`) for all **21 independent events**.
2. **Binary event classification** (`Anomaly` vs `Normal`) compared against a calibrated threshold ($\tau = 1.0998$ for Ridge P95).
3. **Component Attribution Profile** across **7 physical subsystems** + ranked sensor residuals (`feature_contribution_ranking.csv`).
4. **Interactive 9-Page Streamlit Dashboard** ([app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py)) visualizing fleet health, live/historical time series, event investigation, benchmark comparisons, and static maintenance SOP checklists.

### 11. Who would use this system in a real wind farm?
* **Fleet / Asset Managers:** Use **Page 1 (Overview)** to see which turbines have elevated risk scores and monitor farm-wide trends.
* **Reliability / SCADA Data Engineers:** Use **Page 2 (Live Monitoring)**, **Page 3 (Anomaly Events)**, and **Page 4 (Component Analysis)** to investigate residuals, compare anomalous events against healthy controls (like `E71`), and verify root subsystems before trusting an alert.
* **Field O&M Technicians:** Use **Page 8 (Maintenance Guide)** checklists before climbing the turbine nacelle so they bring the right inspection tools (oil sampling kits, thermography, grease guns, megger tester).

### 12. What practical benefits can this system provide?
* Uses **existing 10-minute SCADA data** with zero additional sensor hardware cost.
* Distinguishes genuine operating anomalies from normal seasonal or high-wind heating (`70%` Specificity on healthy control windows while capturing `90.9%` = `10/11` anomaly events in our offline benchmark).
* Saves diagnostic inspection time by decomposing alarms across 7 mechanical/electrical subsystems instead of giving a single opaque flag.

### Simple Real-World Example (Analogy + Actual Project Numbers)
* **Analogy:** Imagine driving your car up a steep mountain on a `40 °C` afternoon. Your engine temperature rises to `95 °C`, which is **normal** for that steep hill and hot weather. Now imagine cruising slowly on a flat road on a `5 °C` winter morning and the engine hits `95 °C` — **anomalous**, even though the thermometer shows the same `95 °C`!
* **In WINDGUARD AI (Actual Project Example — Turbine `A10`, Event `E40` at `2023-01-20 02:40:00`):**
  * The turbine is stopped in light wind (`wind = 1.2 m/s`, `ambient temp = 6.0 °C`, `rotor = 0.0 rpm`, `pitch = 89.4°`).
  * Under normal healthy physics, our Ridge NBM predicts the Generator Non-Drive-End bearing rise above ambient (`dT_genbrg_nde`) should be **`12.75 °C`**.
  * The actual sensor reads `sensor_14_avg = 205.0 °C`, so actual rise over ambient is `205.0 - 6.0 =` **`199.0 °C`**.
  * Residual = `199.0 - 12.75 = +186.25 °C`. Divided by normal training variation ($\sigma_{\text{train}} = 9.41^\circ\text{C}$), the standardized score is **`Z = +19.79σ`** — an unmistakable mechanical thermal anomaly!

---

# PART 2: EXPLAIN MY ARCHITECTURE DIAGRAM BLOCK BY BLOCK

Look directly at your uploaded architecture diagram (`media_1794416421450_955d163c.jpg`). Below is the exact block-by-block mapping to your actual codebase, highlighting where the diagram matches vs diverges from code.

```text
INPUT
  ↓
DATA PREPARATION (Data Preprocessing → Event Analysis → Feature Engineering)
  ↓
NORMAL BEHAVIOUR MODELLING (NBM: Ridge, DT, RF, XGBoost)  ←──  Leakage-Controlled Validation (LOEO-CV)
  ↓
EXPECTED COMPONENT BEHAVIOUR (Predict expected sensor/component values)
  ↓
RESIDUAL CALCULATION (Actual − Expected)
  ↓
ANOMALY SCORING AND CLASSIFICATION
  ↓
ANOMALOUS?  ── YES → Anomaly Detected ──┐
            ── NO  → Normal Event     ──┴─→ OUTPUT / EVALUATION
```

### Block 1: INPUT (`Wind Farm SCADA Data` + `Operational data (10-minute interval)`)
* **What it is:** Raw operational time-series telemetry and ground-truth event metadata.
* **Why required:** Provides both historical healthy sensor measurements (to learn baseline turbine physics) and labelled failure/normal event windows (to evaluate detection).
* **Input → Processing → Output:** `22` raw CSV files (`datasets/*.csv`, `;`-delimited, `1,196,747` rows × `86` cols) + `event_info.csv` + `feature_description.csv` → ingested read-only → fed to Data Preparation.
* **Python File:** Raw files live in `datasets/`, [event_info.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/event_info.csv), [feature_description.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/feature_description.csv). Read by [src/clean_data.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/clean_data.py) and [src/build_analysis_base.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/build_analysis_base.py).

### Block 2: DATA PREPARATION (`Data Preprocessing` → `Event Analysis` → `Feature Engineering`)
* **Sub-block 2a — Data Preprocessing:**
  * *Important Project History:* Phase 1 ([src/clean_data.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/clean_data.py)) created `cleaned_data/cleaned_scada_data.parquet`, **which was later found flawed** in Phase 2 ([reports/phase2_understanding_report.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/phase2_understanding_report.md)) because a per-file `id` column masked **64.49% overlapping duplicate rows**, discarded `event_id` provenance, and ignored a `+1 day` timestamp shift in Events `40` and `71`.
  * **Actual active pipeline** ([src/build_analysis_base.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/build_analysis_base.py)): Detects the `+1 day` shift via 4-sensor fingerprinting, aligns timestamps, verifies ~100% overlap agreement across the 5 turbines (`A0, A10, A11, A13, A21`), deduplicates on `(turbine_uid, time_stamp)` from `1,196,747` rows down to **`425,023` unique observations**, and outputs `analysis_data/scada_unique.parquet` and `analysis_data/scada_by_event.parquet`.
* **Sub-block 2b — Event Analysis:**
  * Verified in [src/analyze_phase2.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/analyze_phase2.py) and [src/analyze_pre_failure.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/analyze_pre_failure.py) (documented in [reports/event_analysis.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/event_analysis.md) and [reports/pre_failure_observation_analysis.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/pre_failure_observation_analysis.md)). Discovered that `E51` and `E72` on `A21` overlap completely (same gearbox failure) and that 10/12 anomalies have zero `status_type_id == 0` rows in pre-event windows, fixing the problem framing to within-window anomaly detection rather than lead-time forecasting.
* **Sub-block 2c — Feature Engineering:**
  * Implemented in [src/phase3_features.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase3_features.py). Takes `425,023 × 85` frozen base and computes **141 engineered features** (total **`226` columns**), enforcing strict backward-only time windows (`3h`, `24h`, `7d`), per-turbine isolation, zero leakage, and preserving genuine `NaN`s. Output: `analysis_data/phase3/engineered_features.parquet` + [feature_manifest.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase3/feature_manifest.csv).

### Block 3: NORMAL BEHAVIOUR MODELLING (NBM) + LOEO-CV SIDE BLOCK
* **What it is:** Trains machine learning regression models per turbine, per fold, and per target channel using **only healthy operational rows** (`status_type_id == 0`) to map 8 operating conditions ($X$) to 21 component health indicators ($Y$).
* **Side Block — `Leakage-controlled validation (LOEO-CV)`:**
  * Step 1 ([src/phase4_step1_feature_inventory.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step1_feature_inventory.py)) assigns every column a strict role (`8 CONDITIONING`, `21 TARGET`, `5 FORBIDDEN` columns checked including `status_type_id` and constant sensors, `192 UNLABELLED` — totaling `226` Phase 3 columns).
  * Step 2 ([src/phase4_step2_loeo_folds.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step2_loeo_folds.py)) merges `E51`+`E72` into `E51_72` to define **21 independent folds** (`11 anomaly`, `10 normal`), creates `loeo_folds.csv`, and passes **7 leakage checks per fold** (`147/147` checks passed).
* **Model Training Files (Step 3):**
  * [src/phase4_step3_ridge_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_ridge_nbm.py) (**Strictly causal**: `time_stamp < event_start`, `StandardScaler` fit on train only, 5-fold `RidgeCV`).
  * [src/phase4_step3_dt_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_dt_nbm.py), [src/phase4_step3_rf_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_rf_nbm.py), [src/phase4_step3_xgb_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_xgb_nbm.py) (*Audit note:* these three use `~ho_mask`, meaning they include future normal data after `event_end`, unlike Ridge!).
* **Output:** `441` model fits per algorithm family (`21 folds × 21 targets`), writing `782,187` held-out prediction rows to `analysis_data/phase4/nbm/<model>/<model>_predictions.parquet`. (**Note:** No `.pkl` or `.joblib` weights files are saved; only predictions and metadata CSVs are stored.)

### Block 4: EXPECTED COMPONENT BEHAVIOUR (`Predict expected sensor/component values`)
* **What it is:** The inference output $\hat{Y} = \hat{f}(X_{\text{heldout}})$ produced inside the same Step 3 scripts immediately after each fold's model is fitted.
* **Why required:** Represents the counterfactual *"what should this gearbox/bearing/transformer signal read right now if the turbine were healthy under this exact wind speed, pitch, RPM, ambient temp, and power?"*
* **Connection:** Supplies `actual_value` and `predicted_value` columns in `<model>_predictions.parquet` directly to Step 4+5.

### Block 5: RESIDUAL CALCULATION (`Actual – Expected`)
* **What happens internally:** Implemented in [src/phase4_step45_residuals_zscore.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step45_residuals_zscore.py) (Ridge) and [src/phase4_step45_residuals_zscore_generic.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step45_residuals_zscore_generic.py) (DT, RF, XGB).
  1. Computes raw residual $r(t) = y_{\text{actual}}(t) - \hat{y}_{\text{predicted}}(t)$.
  2. Standardizes into a dimensionless **Z-score** using training-fold error statistics: $Z(t) = (r(t) - \mu_{\text{train}}) / \sigma_{\text{train}}$.
     * *Ridge implementation* re-fits the exact 441 models on training data to compute empirical $\mu_{\text{train}}$ and $\sigma_{\text{train}}$ (`ddof=1`) and drops `28,032` NaN target rows (`754,155` clean Z-score rows).
     * *DT/RF/XGB generic script* approximates $\mu_{\text{train}} = 0.0$ and $\sigma_{\text{train}} = \text{RMSE}_{\text{train}}$.
* **Output:** `raw_residuals.parquet`, `zscored_residuals.parquet`, `norm_params.csv`.

### Block 6 & Block 7: ANOMALY SCORING, CLASSIFICATION & DECISION (`Anomalous? YES / NO`)
* **What happens internally:** Split across **Step 6** and **Step 7**:
  1. **Step 6 ([src/phase4_step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py) / `_generic.py`):**
     * Takes $|Z|$ (`abs_z`), averages $|Z|$ within each of the 7 component groups per timestamp, then averages across the 7 component groups so every subsystem has **equal weight** regardless of signal count → `event_observation_score` $H(t)$.
     * Aggregates each event's timestamps via 3 strategies: **Median** (`event_median_score`), **95th Percentile** (`event_p95_score`), and **Persistence** (`persistence_score` = fraction of rows with $H(t) > 2.5$).
  2. **Step 7 ([src/phase4_step7_unified_eval.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step7_unified_eval.py)):**
     * Compares event score against the optimal F1-maximizing threshold ($\tau = 1.0998$ for Ridge P95).
     * Decision diamond: `if score >= 1.0998` → **Anomaly Detected** (`YES`), else → **Normal Event** (`NO`).

### Block 8: OUTPUT / EVALUATION (`Event-level results`, `Component attribution`, `Detection metrics and reports`)
* **Event-level results & Detection metrics:** Computed by Step 7 (`analysis_data/phase4/evaluation/unified/model_comparison_summary.csv` and `best_model_config.json`), reporting ROC-AUC, PR-AUC, F1, Precision, Recall (Detection Rate), FPR (False Alarm Rate), TP/FP/TN/FN across all 12 `(model × strategy)` pairs.
* **Component attribution:** Computed by **Step 8** ([src/phase4_step8_component_attribution.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step8_component_attribution.py)) producing `component_attribution_matrix.csv` (ranking the 7 component median scores to name `primary_component`) and **Step 9** ([src/phase4_step9_shap_explanations.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step9_shap_explanations.py)) producing `feature_contribution_ranking.csv` (global mean $|r|$ ranking; *note: despite its filename, it computes mean absolute residuals, NOT SHAP*).
* **Visual Delivery:** Loaded dynamically by [src/dashboard_data.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/dashboard_data.py) and displayed in [app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py).

### End-to-End Single-Observation Data Journey Example (`E40`, Turbine `A10`)
1. **Input (`datasets/40.csv`):** Timestamp `2023-01-20 02:40:00` records `sensor_0_avg = 6.0 °C`, `wind_speed_3_avg = 1.2 m/s`, `sensor_5_avg = 89.4°`, `power_30_avg = -0.0008`, `sensor_14_avg = 205.0 °C`.
2. **Data Preparation (`build_analysis_base.py` → `phase3_features.py`):** Event `40` shifted `-1 day` onto canonical grid (`scada_unique.parquet`), then `dT_genbrg_nde = 205.0 - 6.0 = 199.0 °C`, `op_power_bin = 0.0`, `op_wind_bin = 0.0`.
3. **NBM (`phase4_step3_ridge_nbm.py`, Fold 1):** Trained strictly on `A10` `status=0` rows prior to `2022-12-26 00:00:00` (`43,369` rows); `StandardScaler` scales the 8 inputs; `RidgeCV` selects `best_alpha = 1000.0` for target `dT_genbrg_nde`.
4. **Expected Value:** Given wind `1.2 m/s` and near-zero power, Ridge predicts healthy `dT_genbrg_nde` = `12.7476 °C`.
5. **Residual & Z-Score (`step45`):** `Residual = 199.0 - 12.7476 = +186.2524 °C`. Dividing by `sigma_train = 9.4121 °C` yields `Z = +19.7886σ`.
6. **Scoring (`step6`):** Averaging $|Z|$ inside `Generator_Bearing` gives `14.6923`; averaging across all 7 subsystem groups at that timestamp gives `H(t) = 3.8100`. Taking the 95th percentile of $H(t)$ over all `4,507` timestamps in `E40` gives `event_p95_score = 3.7879`.
7. **Classification (`step7`):** `3.7879 >= 1.0998` → **Anomaly Detected** (matches ground-truth `anomaly`).
8. **Output (`step8` + Dashboard):** Under `component_p95`, `Generator_Bearing` scores `22.84` (**54.6% share**, Rank #1), directly matching Event 40's ground truth `"Generator bearing failure"`.

---

# PART 3: EXPLAIN EVERY MACHINE LEARNING ALGORITHM

> **VERIFICATION CHECK (CRITICAL):** Unlike many student projects that draw boxes in diagrams without coding them, **ALL FOUR regression models (`Ridge`, `Decision Tree`, `Random Forest`, `XGBoost`) ARE genuinely trained, Z-scored, scored across 21 folds × 21 targets = 441 models each (`782,187` prediction rows each), and benchmarked in [model_comparison_summary.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/model_comparison_summary.csv) and Dashboard Page 5!**  
> **HOWEVER**, audit inspection proved a crucial difference in training/tuning rigor: `Ridge` (`phase4_step3_ridge_nbm.py`) uses strict causal cutoff `time_stamp < event_start` and 5-fold `RidgeCV`, whereas `DT` uses `~ho_mask` + 3-fold depth CV, and `RF` and `XGB` use `~ho_mask` + hardcoded fixed hyperparameters (NO CV tuning).

### A. Normal Behaviour Model (NBM) — Core Concept
* **What does "normal behaviour" mean?** The expected thermal, mechanical, and electrical state of a healthy turbine (`status_type_id == 0`) operating smoothly at a given wind speed, ambient temperature, rotational speed, blade pitch, and power output.
* **How does it learn normal behaviour?** It fits a supervised **regression** function $\hat{y}_i = f_i(X)$ strictly on confirmed normal (`status == 0`) observations where no fault alarm is active.
* **Input features ($X$) vs Target variables ($Y$):**
  * **$X$ (`8` CONDITIONING columns):** Ambient/aerodynamic/load drivers (`sensor_0_avg`, `wind_speed_3_avg`, `sensor_5_avg`, `sensor_18_avg`, `power_30_avg`, `sensor_52_avg`, `op_power_bin`, `op_wind_bin`).
  * **$Y$ (`21` TARGET columns):** Health signatures that heat up, vibrate/vary, or lose efficiency when components degrade (`dT_gbx_brg`, `dT_genbrg_nde`, `dT_hyd_oil`, `dT_trafo`, `power_curve_dev`, etc.).
* **Why predict expected sensor values instead of directly predicting failure (`0`/`1`)?**
  1. Direct failure classification (`0/1`) needs hundreds of examples of every failure type — our dataset only has **11 independent anomalies** (and only 1 Transformer failure!).
  2. Direct classifiers fail when an unseen fault type happens; an NBM only needs healthy data to catch **any** physical departure from equilibrium.
  3. SCADA temperatures rise normally under high power/summer weather; predicting expected $\hat{y}(t)$ subtracts away weather and load effects!

### B. Ridge Regression (Primary / Best-Performing NBM)
* **Simple Explanation:** Linear regression draws a straight line (or hyperplane in 8D) relating weather & load inputs to component temperature. **Ridge Regression** adds a penalty ("leash") so none of the feature weights become ridiculously huge when two inputs (like wind speed and power output) move together.
* **Technical / Mathematical Principle:** $L_2$-regularized Ordinary Least Squares regression, solving a closed-form convex quadratic optimization problem over standardized conditioning inputs $\tilde{X} \in \mathbb{R}^{n \times 8}$.
* **Objective / Loss Function:**
  $$\min_{\beta, \beta_0} \sum_{t=1}^{n} \left( y(t) - \beta_0 - \sum_{j=1}^{8} \beta_j \tilde{x}_j(t) \right)^2 + \alpha \sum_{j=1}^{8} \beta_j^2$$
  Closed-form solution: $\hat{\beta} = (\tilde{X}^T \tilde{X} + \alpha I)^{-1} \tilde{X}^T (y - \bar{y})$.
* **What does `alpha` ($\alpha$) do?** Controls regularization strength: $\alpha \to 0$ gives standard unregularized linear regression (high variance under correlated features); large $\alpha$ shrinks weights $\beta_j$ toward zero (smoother, less sensitive to collinear noise). In [phase4_step3_ridge_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_ridge_nbm.py), 5-fold `RidgeCV` selects $\alpha \in \{0.01, 0.1, 1, 10, 100, 1000, 10000\}$ per fold and target (all 7 candidate values were selected across the 441 models!).
* **Why Ridge works well with correlated SCADA features (Multicollinearity):** Wind speed (`wind_speed_3_avg`), rotor RPM (`sensor_52_avg`), generator RPM (`sensor_18_avg`), and grid power (`power_30_avg`) are strongly correlated. Without regularization, $\tilde{X}^T \tilde{X}$ becomes nearly singular (ill-conditioned), making OLS weights unstable (`+5000` on rotor speed, `-5000` on generator speed). Adding $+\alpha I$ to the diagonal stabilizes matrix inversion and produces smooth, thermodynamically consistent extrapolations when wind/temperature hits boundary values.
* **Confirmation in Code:** **Confirmed #1 model** in [best_model_config.json](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/best_model_config.json) (ROC-AUC `0.7909`, F1 `0.8333`, Detection Rate `90.9%`) and **only** model whose training code strictly enforces `time_stamp < event_start` and exact empirical $(\mu_{\text{train}}, \sigma_{\text{train}})$.
* **Advantages:** Fast closed-form fit, immune to multicollinearity explosions, extrapolates smoothly along physical trends, linear weights are transparent.
* **Disadvantages:** Assumes linear additive mapping in the 8 conditioning features (though `op_power_bin`, `op_wind_bin` provide mild regime stepping), cannot natively learn sharp saturation curves without polynomial/nonlinear basis functions.
* **Output:** Continuous scalar prediction $\hat{y}(t)$ stored in `ridge_predictions.parquet` (`782,187` rows).

### C. Decision Tree Regression (CART)
* **Simple Explanation:** Plays a game of "20 Questions" with if-else splits (e.g., *"Is Power > 0.4? If yes, is Ambient Temp > 20 °C? Then predict +34 °C"*).
* **How it splits data & Nodes/Branches/Leaves:** Starts at a **root node** containing all training rows, greedily searches every feature $j$ and threshold $s$ that minimizes sum of squared errors of the two child halves, creates **branches** (`<= s`, `> s`), and stops at **leaf nodes** (depth bounded by `max_depth`), outputting the arithmetic mean of training targets $y$ inside that leaf.
* **Objective / Loss Function (MSE splitting criterion):** At split $(j, s)$ dividing node $R$ into $R_1 = \{x_j \le s\}$ and $R_2 = \{x_j > s\}$:
  $$\min_{j, s} \left[ \sum_{x_i \in R_1} (y_i - \bar{y}_{R_1})^2 + \sum_{x_i \in R_2} (y_i - \bar{y}_{R_2})^2 \right]$$
* **Suitability for SCADA:** Captures nonlinear transitions (cut-in wind speed, pitch control regime change around rated wind), **but** produces discontinuous staircase predictions and **cannot extrapolate** beyond the training leaf averages during extreme ambient weather or turbine trips!
* **Usage in Project:** [src/phase4_step3_dt_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_dt_nbm.py) fits 441 `DecisionTreeRegressor` models with 3-fold CV tuning `max_depth` $\in \{4, 6, 8, 10\}$ on standardized targets (`DT+P95` ROC-AUC = `0.7364`, `DT+Persistence` = `0.7545`).
* **Advantages / Disadvantages:** Captures nonlinearity automatically and fast (`3`-fold CV), but high variance, step-function artifacts, and poor boundary extrapolation.

### D. Random Forest Regression
* **Simple Explanation:** Instead of trusting one strict Decision Tree, grow a "committee" of `30` slightly randomized trees built on slightly shuffled copies of the training data, and average their temperature predictions.
* **Ensemble Learning & Bagging:** **Ensemble learning** combines many base learners to beat any single weak/high-variance learner. **Bagging (Bootstrap Aggregating)** draws $B$ random samples with replacement from the training set, trains an independent Decision Tree $T_b(x)$ on each bootstrap sample using a random feature subset per split (`max_features`), and averages them:
  $$\hat{y}_{\text{RF}}(x) = \frac{1}{B} \sum_{b=1}^{B} T_b(x)$$
* **Difference from Decision Tree:** Smooths out a single tree's brittle split boundaries and lowers prediction **variance** by averaging decorrelated trees — while still remaining unable to extrapolate outside training min/max target bounds!
* **Usage in Project:** [src/phase4_step3_rf_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_rf_nbm.py) fits 441 `RandomForestRegressor` models with **fixed hyperparameters** (`n_estimators=30`, `max_depth=5`, NO CV tuning; `RF+P95` ROC-AUC = `0.7364`, `RF+Persistence` = `0.7364`). Notice `n_estimators=30, max_depth=5` is relatively shallow/small for speed (`[HIGH-SPEED OPTIMIZED]`), which limits expressiveness alongside tree flat-extrapolation limits!

### E. XGBoost Regression (Extreme Gradient Boosting)
* **Simple Explanation:** Instead of building trees independently in parallel (like Random Forest), **boosting** builds trees one after another in a relay team: Tree 1 predicts temperature, Tree 2 specifically tries to fix the leftover mistakes (residuals) of Tree 1, Tree 3 fixes Tree 1+2's errors, and so on.
* **Mathematical Principle & Objective Function:** Additive second-order gradient tree boosting minimizing regularized squared error at boosting step $m$:
  $$\mathcal{L}^{(m)} = \sum_{i=1}^{n} \left[ g_i f_m(x_i) + \frac{1}{2} h_i f_m^2(x_i) \right] + \gamma T + \frac{1}{2} \lambda \sum_{k=1}^{T} w_k^2$$
  where $g_i = \partial_{\hat{y}} \ell(y_i, \hat{y}_i^{(m-1)}) = \hat{y}_i^{(m-1)} - y_i$ (first-order gradient for squared error), $h_i = 1$ (second-order Hessian), $T$ is leaf count, and $\gamma, \lambda$ penalize tree complexity and leaf weights. Final output sums $\eta \sum_{m=1}^{M} f_m(x)$ (`learning_rate` $\eta = 0.1$).
* **Difference from Random Forest:** RF builds independent deepish trees in parallel to **reduce variance** (bagging); XGBoost builds sequential shallow trees to **reduce bias** (boosting) with explicit $L_1/L_2$ leaf regularization.
* **Usage in Project:** [src/phase4_step3_xgb_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_xgb_nbm.py) fits 441 `XGBRegressor` models with **fixed hyperparameters** (`n_estimators=100`, `max_depth=4`, `learning_rate=0.1`, NO CV tuning). It ranked **#2 overall** under `persistence_score` (ROC-AUC = `0.7773`, PR-AUC = `0.8354`, Recall = `81.8%`, FAR = `30.0%`), and achieved `100%` recall (`11/11`) under P95 — at the cost of `60%` false alarms (`6/10` normal events flagged).

---

# PART 4: EXPLAIN THE MATHEMATICS AND ANOMALY DETECTION

Let's walk step-by-step through the exact equations implemented in your Python pipeline, with real numbers extracted directly from `analysis_data/phase4/`!

### 1. Expected Component Behaviour ($\hat{y}_i(t)$) vs Actual Sensor Value ($y_i(t)$)
* **$y_i(t)$ (`actual_value`):** Observed measurement of target channel $i$ at 10-minute timestamp $t$ (e.g., `dT_genbrg_nde = sensor_14_avg - sensor_0_avg`).
* **$\hat{y}_i(t)$ (`predicted_value`):** What the turbine's trained NBM says $y_i(t)$ should normally be under operating conditions $X(t)$.

### 2. Residual Calculation ($r_i(t)$)
$$\text{Residual} = r_i(t) = y_{\text{actual}, i}(t) - \hat{y}_{\text{predicted}, i}(t)$$
* **Why residuals detect unusual behaviour:** If ambient temperature doubles power load heats the generator normally, **both** $y_{\text{actual}}$ and $\hat{y}_{\text{predicted}}$ rise together, so $r_i(t) \approx 0$. Only **unmodelled heat, friction, electrical imbalance, or efficiency loss** creates a large residual $r_i(t)$!

### 3. Standardization & Z-Score ($Z_i(t)$)
* Raw temperature residuals cannot be compared fairly across components:
  * In Fold 1 (`A10`), normal hydraulic oil delta `dT_hyd_oil` varies tightly ($\sigma_{\text{train}} = 2.73^\circ\text{C}$), while generator NDE bearing delta `dT_genbrg_nde` varies more ($\sigma_{\text{train}} = 9.41^\circ\text{C}$), and `gear_ratio` varies by only $\sigma_{\text{train}} \approx 0.13$ in Fold 2!
* To place all 21 targets on a **dimensionless "how many normal standard deviations away?" scale**, Step 4+5 ([phase4_step45_residuals_zscore.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step45_residuals_zscore.py)) computes the **Mean ($\mu_{\text{train}}$)** and **Sample Standard Deviation ($\sigma_{\text{train}}$, `ddof=1`)** of residuals **on the healthy training fold ONLY**, then transforms each held-out residual:
$$Z_i(t) = \frac{r_i(t) - \mu_{\text{train}, i}}{\sigma_{\text{train}, i}}$$
* **Real Numerical Example 1 — Normal Event `E71` (Fold 2, `A0`, `dT_gbx_brg` at `2023-01-10 12:30:00`):**
  * `actual_value` = `19.0 °C`, `predicted_value` = `36.1689 °C`
  * `residual` = `19.0 - 36.1689 = -17.1689 °C`
  * Training baseline: $\mu_{\text{train}} \approx 0.0$ (`-1.33e-13`), $\sigma_{\text{train}} = 3.1674^\circ\text{C}$
  * $Z = (-17.1689 - (-1.33 \times 10^{-13})) / 3.1674 = \mathbf{-5.4205\sigma}$ (a transient cooler reading at start/ramp, $|Z| = 5.4205$). Notice `actual_value` at `2023-01-02 00:00:00` was `39.0 °C` vs `predicted = 38.75 °C` ($Z = +0.08\sigma$, completely normal!).
* **Real Numerical Example 2 — Anomaly Event `E40` (Fold 1, `A10`, `dT_genbrg_nde` at `2023-01-20 02:40:00`):**
  * `actual_value` = `199.0 °C` (`205.0` bearing minus `6.0` ambient), `predicted_value` = `12.7476 °C`
  * `residual` = `199.0 - 12.7476 = +186.2524 °C`
  * Training baseline: $\mu_{\text{train}} \approx 0.0$, $\sigma_{\text{train}} = 9.4121^\circ\text{C}$
  * $Z = 186.2524 / 9.4121 = \mathbf{+19.7886\sigma}$!

### 4. Composite Per-Observation Anomaly Score $H(t)$ and P95 Aggregation
Verified directly in [src/phase4_step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py) lines 179–289:
1. Take absolute magnitude $|Z_i(t)|$ so both extreme positive overheating and extreme negative sensor drops count.
2. **Equal-Component Hierarchy (anti-bias):** Within each of the `G = 7` component groups $g$, average $|Z_i(t)|$ over available targets inside $g$:
   $$S_g(t) = \frac{1}{|g|} \sum_{i \in g} |Z_i(t)|$$
   Then average across the `G` component groups available at timestamp $t$:
   $$H(t) = \frac{1}{G(t)} \sum_{g=1}^{G(t)} S_g(t)$$
   *(Note: Older project reports wrote $\max_i Z_i(t)$, which is **NOT** what your code implements! Your code uses this equal-component mean $H(t)$!)*
3. **Why P95 Aggregation (`np.percentile(H(t), 95)`) instead of Mean or Maximum?**
   * **Why not Median / Mean?** Real anomalies often affect a subset of hours/days within a 1–4 week window (`E40` spans 4,507 rows = 31.3 days, `event_median_score = 0.9823`!). Median dilutes localized fault excursions into the background (`0.6980` PR-AUC and `90%` FAR for Ridge Median!).
   * **Why not Maximum?** A single corrupted 10-minute telemetry glitch or start-up spike (`E71` had one transient `gear_ratio` reading $Z = 11.53\sigma$ even though it's completely healthy!) would trip the alarm if we used `max`.
   * **Why P95 works:** Looking at the top 5% (`95th percentile`) ignores isolated single-interval glitches (up to ~5% of the window) while strongly capturing sustained or multi-hour anomaly episodes. On Ridge, P95 creates a `+0.4268` mean score gap between anomalies (`1.5128`) and normal controls (`1.0860`), vs only `+0.0607` for Median!

### 5. Threshold Calibration & Actual Dashboard Example (`E71`)
* In [src/phase4_step7_unified_eval.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step7_unified_eval.py), sweeping the Precision-Recall curve selects the F1-maximizing cutoff for Ridge + P95 as **`1.0998`**.
* **Classification Rule:** If `Score >= 1.0998` → `Anomaly`; if `Score < 1.0998` → `Normal`.
* **Actual Dashboard Example — Event `E71` (Turbine `A0`):**
  * **Anomaly Score (`event_p95_score`) = `0.9832`**
  * **Normal Threshold = `1.0998`**
  * **What these mean:** Across all `2,017` valid 10-minute intervals in Event `E71`, 95% of timestamps have an equal-weighted composite residual deviation $H(t)$ of **at most `0.9832` standard deviations**, and the typical median $H(t)$ is only `0.6163`. Because `0.9832 < 1.0998` (`margin = -0.1166` below the decision boundary), the NBM classifies `E71` as **`Normal`** — matching its verified operator ground-truth label (`normal`).

### 6. Critical Distinction: Unusual Reading vs Anomalous Event vs Confirmed Failure
1. **Unusual Sensor Reading (Timestamp-level excursion):** A single 10-minute $|Z_i(t)|$ spike (e.g., `E71` hitting $Z = 11.53\sigma$ on `gear_ratio` at `2023-01-15 14:20:00`). Could be transient curtailment, sensor noise, or startup inertia.
2. **Anomalous Event (Statistical window departure):** A sustained elevated score across an event window (`event_p95_score >= 1.0998`). Means behavior statistically diverges from historical `status=0` physics (e.g., `E92` has score `1.3875`, triggering a False Positive even though it is logged `normal`!).
3. **Confirmed Physical Turbine Failure (Ground Truth):** Verified physical hardware degradation documented in maintenance/event logs (`event_info.csv`: e.g., `E40` Generator bearing failure, `E68` Transformer failure). **Crucial Viva Point:** A model score crossing `1.0998` is a statistical hypothesis requiring inspection — **never automatic proof of physical breakage** (explicitly stated in your dashboard's *ML Reviewer Axiom* on Page 3!).

---

# PART 5: EXPLAIN LOEO CROSS-VALIDATION

### 1–4. Cross-Validation, Training Data, Testing Data & Why Validation Matters
* **Simple Language:** If you study using the exact exam questions and answers beforehand, getting 100% doesn't prove you learned the subject. Cross-validation rotates which part of your data is kept hidden as the "exam" (`testing data`) while the model studies only the remaining part (`training data`).
* **Technical Explanation:** Model validation estimates out-of-sample generalization error. In our pipeline, **Training Data** consists strictly of historical healthy rows (`status_type_id == 0`), and **Testing (Held-Out) Data** consists of the complete chronological window `[event_start, event_end]` of the target event being evaluated.

### 5–7. Data Leakage, Temporal Autocorrelation & Why Random Split Fails
* **Data Leakage:** When information from outside the valid training time/scope (future measurements, held-out event labels, or test-set means/stds) sneaks into model fitting, scaling, feature construction, or threshold tuning.
* **Temporal Autocorrelation:** At 10-minute resolution, temperature at `12:10` is ~99.5% correlated with temperature at `12:00` and `12:20` because a massive steel gearbox holds thermal inertia.
* **Why random 80/20 splitting fails:** A random split puts `12:00` and `12:20` in Training and `12:10` in Testing. The model trivially interpolates `12:10` from its immediate neighbors and scores ~99.9% fake accuracy — then crashes on a future real failure week where none of that week's neighbors exist in training! (Specifically flagged in Tautz-Weinert & Watson [2017] and Allal et al. [2024]).

### 8–12. What is Leave-One-Event-Out (LOEO-CV) & How One Fold Works?
* **Definition:** Instead of holding out random rows or random days, **one entire chronological operational event window** (a multi-day failure episode or normal control period) on turbine $T$ is held out as the test fold, and the model is trained on healthy (`status == 0`) historical rows of turbine $T$.
* **Verified Fold & Event Counts ([loeo_folds.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/folds/loeo_folds.csv)):**
  * Raw [event_info.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/event_info.csv) has **22 rows** (`12` anomaly, `10` normal).
  * **Excluded / Merged Window:** Events **51** (`Gearbox bearings damaged`, `2023-10-06`–`2023-10-17 16:10`) and **72** (`Gearbox failure`, `2023-10-10`–`2023-10-17 08:40`) on Turbine `A21` overlap completely (`72` sits inside `51`) and describe the same gearbox failure. Step 2 merges them into ONE independent event **`E51_72`** (spanning earliest start `2023-10-06 01:30` to latest end `2023-10-17 16:10`, `1,673` rows).
  * **Total Evaluated Folds:** **21 independent LOEO folds** = **11 anomaly events** + **10 normal control events** across all 5 turbines (`A0`: 5 folds, `A10`: 5 folds, `A11`: 4 folds, `A13`: 4 folds, `A21`: 3 folds).
  * *(Bonus Code Audit Detail)*: Phase 2 found Events `40` and `71` carried a `+1 day` raw offset (`event_start_aligned`), but `step2` read raw `event_start`/`event_end`, shifting `E40` and `E71` window edges by 1 day (`4,507` vs `4,508` rows).
* **5-Event Mini Example (Turbine `A0`'s 5 folds):**
  Suppose `A0` has events ordered chronologically: `E71` (Jan, Normal), `E24` (Apr–May, Normal), `E73` (Jun, Anomaly), `E0` (Aug, Anomaly), `E26` (Oct, Anomaly):
  * **Fold A (`E71`, Jan 2023):** Train on healthy (`status=0`) `A0` rows before Jan 2 (`45,238` rows) → Test on `E71` (`2,017` rows).
  * **Fold B (`E24`, Apr 2023):** Train on healthy `A0` rows before Apr 27 (`61,871` rows) → Test on `E24` (`1,995` rows).
  * ...
  * **Fold E (`E26`, Oct 2023):** Train on healthy `A0` rows before Oct 12 (`79,735` rows) → Test on `E26` (`1,009` rows).

### 13. Limitations of LOEO
1. Sample size is small (`N = 21` independent events), so exact binomial confidence intervals are wide (1 missed anomaly = ±9.1% recall; 1 false alarm = ±10% FAR).
2. Different folds have unequal training history lengths (`41,074` rows in earliest Fold 8 `E13` up to `80,723` rows in Fold 21 `E17`; target `gear_ratio__std_24h` goes as low as `20,940` valid rows in Fold 1 due to rotor RPM filter).
3. Does not test **zero-shot cross-turbine transfer** (new turbine with zero history), because every fold trains on that same turbine's past.

### STRICT CODE-LEVEL LEAKAGE AUDIT OF YOUR VALIDATION PIPELINE
| Pipeline Stage | Leakage Risk | What Your Actual Source Code Does ([src/](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/)) | Verdict |
|---|---|---|---|
| **1. Data Cleaning & Aligning** | Phase 1 `interpolated`/`dropped` without duplicate checks | Superseded by `build_analysis_base.py`; `scada_unique.parquet` leaves genuine NaNs untouched & deduplicates cleanly. | **NO LEAKAGE** |
| **2. Feature Engineering** | Future-looking windows, cross-turbine spillover | `phase3_features.py` processes per-turbine (`groupby("turbine_uid")`), uses strictly backward windows `(T-w, T]`, shifting expanding power curve by `.shift(1)`. Never reads `status_type_id`. Verification summary proves `future_probe_past_unchanged: true`, `isolation_bitwise_identical: true`. | **NO LEAKAGE** |
| **3. Feature Selection / Inventory** | Using labels `status_type_id`, `event_id`, `train_test`, or dead sensors | `phase4_step1_feature_inventory.py` explicitly marks them `FORBIDDEN`, restricted to domain-chosen `8 CONDITIONING` + `21 TARGET` columns. *(Manual domain curation, not test-score peeking).* | **NO LEAKAGE** |
| **4. Fold Split & Training Mask** | Training on faulted rows (`status!=0`) or future rows after `event_end` | `step2` verifies 7 checks/fold (`147/147`). **Ridge** (`step3_ridge_nbm.py`) enforces `time_stamp < event_start` & `status == 0`. **CRITICAL AUDIT FINDING:** **`dt`, `rf`, and `xgb`** (`step3_dt/rf/xgb_nbm.py`) use `(~ho_mask)`, which **ALLOWS future normal data after `event_end` into training**! Also **Step 2** used native `event_start` rather than `event_start_aligned` for E40/E71. | **CLEAN FOR RIDGE; FUTURE-NORMAL LEAKAGE IN DT/RF/XGB BENCHMARKS** |
| **5. Scaling & Z-Score Stats** | Fitting `StandardScaler` or $(\mu, \sigma)$ on full dataset / test fold | `Ridge` fits `StandardScaler` on `X_train` only (`.transform()` on heldout) and computes $(\mu_{\text{train}}, \sigma_{\text{train}})$ on training residuals only. Generic script (`dt/rf/xgb`) sets $\mu=0$ and $\sigma=\text{RMSE}_{\text{train}}$ (training only). | **NO LEAKAGE** |
| **6. Threshold Calibration (`1.0998`)** | Choosing decision threshold using held-out event labels | **CRITICAL AUDIT FINDING:** `ieee_conference_paper.html` claimed threshold was calibrated per-fold on control events only. Actual `phase4_step7_unified_eval.py` sweeps `precision_recall_curve(y_true, y_scores)` **across ALL 21 events jointly** (using held-out `anomaly` and `normal` labels) to pick `optimal_threshold = 1.0998` maximizing F1! Therefore, threshold `1.0998` is **in-sample post-hoc optimized on the 21 event scores** (though ranking metrics `ROC-AUC` & `PR-AUC` are threshold-free). | **POST-HOC THRESHOLD OPTIMISM (DISCLOSE HONESTLY)** |

---

---

# PART 6: EXPLAIN THE DATASET AND FEATURE ENGINEERING

### A. Verified Dataset Profile ([verified_facts.json](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/verified_facts.json), [phase2_understanding_report.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/phase2_understanding_report.md), [validation_summary.json](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase3/validation_summary.json))

| Property | Value (Verified) | Key Explanation / Caveat |
|---|---|---|
| **Wind Farm** | Zenodo Wind Farm A *(Onshore)* | **Wind Farm B does NOT exist** in workspace (`phase4_farm_b` absent). |
| **Number of Turbines** | **5 physical turbines**: `A0`, `A10`, `A11`, `A13`, `A21` | Uncorrected raw offsets made A0/A10 look like 7 machines before Phase 2 alignment. |
| **Raw Phase 1 Observations** | `1,196,747` rows across 22 CSV files (`datasets/*.csv`) | Contained `64.49%` (`771,724`) overlapping rows across overlapping event CSVs! |
| **Deduplicated Phase 2/3 Rows** | **`425,023` unique observations** (`scada_unique.parquet`) | Exact breakdown: `A0` (`94,578`), `A10` (`98,632`), `A11` (`76,484`), `A13` (`80,048`), `A21` (`75,281`). |
| **Raw Columns vs Phase 3 Columns** | `86` raw → `85` unique base (`54` base sensors → `81` stat columns + `3`/metadata + `status`) → **`226` Phase 3 columns** | `141` newly engineered features added in Phase 3 ([phase3_features.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase3_features.py)). |
| **Event Windows (`event_info.csv` → `loeo_folds.csv`)** | `22` logged files → **`21` independent LOEO folds** | **`11` anomaly events** (`12` raw minus merged overlap `51+72`=`E51_72`) + **`10` normal control events**. |
| **Failure Modes (Raw 12 / Indep 11)** | Hydraulic (`6`), Gearbox (`3` raw / `2` indep), Generator Bearing (`2`), Transformer (`1`) | 7 of 12 raw anomaly windows have identical exact duration of `168.0` hours. |
| **Sampling Interval** | **10-minute intervals** (`99.94%–99.97%` exact 10-min fidelity) | `status_counts`: `0` (`367,728` = `86.52%`), `3` (`9,909` = `2.33%`), `4` (`47,386` = `11.15%`). |
| **Date Range** | `2021-12-31 00:00:00` to `2023-11-20 00:40:00` (`689` days) | All 22 labelled events occur in **2023**; 2022 data is unlabelled (`status_type_id` used offline to pick `0` rows). |
| **Missing Values** | `40` raw across 1.19M rows (`20` in `sensor_14_avg`, `20` in `sensor_22_avg`) → **`14` NaNs (`7`+`7`)** on unique `425,023` base | Phase 3 adds intentional `NaN`s in ratio/rolling warmups (`2.38%` of Phase 3 cells = `1,424,321` NaNs; zero fabricated interpolation!). `0` infinite values. |
| **Duplicate Records** | `0` exact row duplicates in raw CSVs; `771,724` cross-file timestamp overlaps removed cleanly in Phase 2 (`0` remaining in Phase 3) | Zero `(turbine_uid, time_stamp)` sensor or status conflicts after `+1 day` alignment of Events 40 & 71. |
| **Gaps & Constant Columns** | `sensor_46`, `sensor_49` = constant `0.0` (turbines run delta mode, not star). Largest SCADA gap = `13.0 h` (A0/10/11/13) and `228.83 h` (A21). | `sensor_46`, `sensor_49` dropped in Phase 1 (`clean_data.py`), excluded from modeling (`FORBIDDEN`) in Phase 4. |

#### Sensor-to-Subsystem Mapping (21 Targets in [phase4_step1_feature_inventory.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step1_feature_inventory.py))
Every subsystem has **exactly 3 target signals (`7 × 3 = 21`)**:

1. **Gearbox (3):** `dT_gbx_brg`, `dT_gbx_oil`, `gbx_brg_minus_oil` *(built from `sensor_11_avg`, `sensor_12_avg`, `sensor_0_avg`)*
2. **Generator_Bearing (3):** `dT_genbrg_de`, `dT_genbrg_nde`, `genbrg_de_minus_nde` *(built from `sensor_13_avg`, `sensor_14_avg`, `sensor_0_avg`)*
3. **Hydraulic (3):** `dT_hyd_oil`, `sensor_5_std`, `sensor_5_std__mean_24h` *(built from `sensor_41_avg`, `sensor_0_avg`, `sensor_5_std` pitch variability)*
4. **Transformer (3):** `dT_trafo`, `trafo_spread`, `dT_trafo__mean_24h` *(built from `sensor_38/39/40_avg`, `sensor_0_avg`)*
5. **Generator_Electrical (3):** `dT_stator`, `stator_spread`, `dT_splitring` *(built from `sensor_15/16/17_avg`, `sensor_19_avg`, `sensor_0_avg`)*
6. **Mechanical (3):** `gear_ratio`, `gear_ratio__std_24h`, `tsr_proxy` *(built from `sensor_18_avg`, `sensor_52_avg`, `wind_speed_3_avg`)*
7. **Power (3):** `power_curve_dev`, `power_curve_dev__mean_24h`, `power_curve_dev__slope_24h` *(built from `power_30_avg`, `wind_speed_3_avg`)*

---

### B. Feature Engineering Explained (Only Features Verified in [src/phase3_features.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase3_features.py))

1. **What is Feature Engineering & Why Perform It?**
   * *Simple:* Raw sensor numbers carry giant distractions (summer vs winter heat, wrapping `359° → 0°` wind angles, fluctuating wind speed). Feature engineering uses physics equations to subtract distractions and highlight subtle stress/drift signals before ML ever touches the data.
2. **Original SCADA Conditioning Inputs Used directly by NBM (`8 CONDITIONING` features):**
   * `sensor_0_avg` (Ambient Temp °C), `wind_speed_3_avg` (Anemometer wind speed m/s), `sensor_5_avg` (Blade pitch angle °), `sensor_18_avg` (Generator rpm), `power_30_avg` (Normalized grid active power), `sensor_52_avg` (Rotor rpm), plus engineered `op_power_bin` and `op_wind_bin`.
3. **Engineered Features Created (`141` total columns across 3 levels in `phase3_features.py`; `21` selected as NBM targets + `2` as conditioning):**
   * **A. Thermal Rise Over Ambient ($\Delta T$, Level 1):**
     * *Inputs & Formula:* $\Delta T_c(t) = T_c(t) - T_{\text{amb}}(t)$ (`sensor_0_avg`). Applied to `dT_gbx_brg` (`sensor_11`), `dT_gbx_oil` (`sensor_12`), `dT_genbrg_de` (`sensor_13`), `dT_genbrg_nde` (`sensor_14`), `dT_hyd_oil` (`sensor_41`), `dT_splitring` (`sensor_19`), `dT_nacelle` (`sensor_43`), `dT_nosecone` (`sensor_53`), plus 3-phase means `dT_stator` ($\text{mean}(s_{15},s_{16},s_{17}) - s_0$) and `dT_trafo` ($\text{mean}(s_{38},s_{39},s_{40}) - s_0$).
     * *Physical Meaning:* Removes outdoor weather / seasonal bias — isolating the net internal **temperature elevation caused by friction and electrical losses**!
   * **B. Bearing & Component Pairwise Temperature Differences (Self-Normalizing, Level 1):**
     * `genbrg_de_minus_nde` = `sensor_13_avg - sensor_14_avg` (Drive-End minus Non-Drive-End generator bearing temp).
     * `gbx_brg_minus_oil` = `sensor_11_avg - sensor_12_avg` (Gearbox HSS bearing minus bulk sump oil temp — **Gearbox bearing temperature deviation**!).
     * *Physical Meaning:* Two sensors inside the same assembly share identical ambient temp and electrical load; subtracting them cancels both ambient weather AND load, isolating asymmetric local friction or poor oil cooling! (Used heavily in detecting `E40` where NDE heated up dramatically relative to DE, hitting `-192.0 °C` → `Z = -24.00σ`!).
   * **C. Three-Phase Thermal & Electrical Imbalance Spreads (Level 1):**
     * Formula: $\max(\text{Phases}) - \min(\text{Phases})$ for `stator_spread` (`sensor_15/16/17`), `trafo_spread` (`sensor_38/39/40`), plus unlabelled `igbt_rotor_spread`, `current_spread`, `voltage_spread`.
     * *Physical Meaning:* A symmetrical healthy 3-phase winding runs evenly across L1/L2/L3; single-phase connection/winding degradation causes asymmetric phase overheating.
   * **D. Power-Curve Deviation (`power_curve_dev`, Level 1 expanding):**
     * *Inputs & Formula:* `power_30_avg` and `wind_speed_3_avg` binned into `0.5 m/s` bins (`0–30 m/s`):
       $$d_{\text{PC}}(t) = P_{\text{actual}}(t) - \text{ExpandingMean}_{t' < t, \text{bin}(t')=\text{bin}(t)}(P)$$
       Strictly causal (`groupby(wb).transform(lambda s: s.expanding().mean().shift(1))`).
     * *Physical Meaning:* Measures aerodynamic/electrical efficiency loss (under-production at the same wind speed due to blade fouling, yaw error, or curtailment).
   * **E. Mechanical Ratios, Wind & Angular Encodings (Level 1):**
     * `gear_ratio` = `sensor_18_avg / sensor_52_avg` (guarded: `NaN` if rotor $\le 5.0$ rpm; checks drivetrain slip/sensor integrity).
     * `tsr_proxy` = `sensor_52_avg / wind_speed_3_avg` (guarded: `NaN` if wind $\le 1.0$ m/s; aerodynamic tip-speed ratio proxy).
     * Also engineered (`UNLABELLED` in Phase 4): `wind_turbulence`, `wind_speed_disagree`, `power_deficit`, and `sin/cos` encodings (`yaw_misalign`, `wind_dir`, `nacelle_dir`).
   * **F. Backward-Looking Rolling Statistics (Level 2 — Time-Based Causal Windows):**
     * **8 Tier-A channels** (e.g., `dT_gbx_brg`, `dT_genbrg_nde`, `dT_hyd_oil`, `power_curve_dev`) over **`3h` (`18` steps)**, **`24h` (`144` steps)**, **`7d` (`1008` steps)** requiring $\ge 75\%$ valid rows (`14 / 108 / 756`): rolling `mean`, rolling `std`, `range_24h` ($\max - \min$), `slope_24h` (backward OLS slope in units/hr), `dev_short_long` ($\text{mean}_{3h} - \text{mean}_{7d}$).
     * **8 Tier-B channels** (`dT_stator`, `dT_trafo`, `dT_splitring`, `stator_spread`, `trafo_spread`, `gear_ratio`, `sensor_5_std`, `sensor_52_std`) over `24h` & `7d`: `mean_24h`, `std_24h`, `mean_7d`, `dev_short_long`.
     * *Targets selected from Level 2 (`5` of the `21` targets):* `sensor_5_std__mean_24h`, `dT_trafo__mean_24h`, `gear_ratio__std_24h`, `power_curve_dev__mean_24h`, `power_curve_dev__slope_24h`.
     * *Physical Meaning:* Rolling means smooth stochastic wind gusts to reveal slow thermal buildup (`dT_trafo__mean_24h`); rolling `std` catches erratic sensor/ratio jitter (`gear_ratio__std_24h`); rolling `slope` measures ramp rate of efficiency loss (`power_curve_dev__slope_24h`).
   * **G. Operating Regime Features (Level 3):**
     * `op_power_bin`: discretizes normalized `power_30_avg` into **8 load bins** (`[-inf, 0.0, 0.05, 0.2, 0.4, 0.6, 0.8, 0.95, inf]`).
     * `op_wind_bin`: `floor(clip(wind_speed_3_avg, 0, 30) / 2.0)` (**2 m/s wind bins** `0..15`).
     * *(Plus `op_state`, `op_frac_producing_24h`, `win_n_obs_*`, `win_has_full_7d` kept as `UNLABELLED`).*
     * *Physical Meaning:* Passing `op_power_bin` and `op_wind_bin` into Ridge Regression gives a linear model piecewise-regime flexibility across idle, partial load, and rated pitch-regulated operation!

---

# PART 7: EXPLAIN COMPONENT ATTRIBUTION

1. **What is Component Attribution?**
   * *Simple:* If an anomaly detector is a smoke alarm, **component attribution** tells firefighters *which room the smoke is thickest in*.
   * *Technical:* Decomposing the multi-target standardized residual vector into subsystem-level summary scores across the **7 component groups** (`Gearbox`, `Generator_Bearing`, `Generator_Electrical`, `Hydraulic`, `Mechanical`, `Power`, `Transformer`) so operators know which assembly deviated most relative to its own healthy variance.

2. **Why required after anomaly detection?**
   * A scalar anomaly score (`3.7879`) tells you *something* on `A10` is abnormal, not *whether to inspect the hydraulic pitch valve or pull the generator bearing*.

3. **How sensors map to subsystems & residuals get grouped:**
   * Explicitly defined in [feature_groups.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/feature_selection/feature_groups.csv) (3 target signals per subsystem × 7 subsystems = 21 channels).
   * In [src/phase4_step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py) lines 141–164, for each `(event, component_group)`:
     * `component_score = median(|z_score|)` across all valid `(timestamp × targets_in_group)` rows.
     * `component_p95 = percentile(|z_score|, 95)` across those rows.

4. **How Relative Contribution (`%`) & Primary Subsystem Are Calculated (Verified in [app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py) lines 564–571 & [step8](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step8_component_attribution.py)):**
   * **On Dashboard Page 4 (`Component Analysis`):** Selects either `component_p95` (when `Event P95` strategy is active) or `component_score` (for Median/Persistence), then normalizes across the 7 groups:
     $$\text{Relative Share}_g(\%) = \frac{C_g}{\sum_{k=1}^{7} C_k} \times 100\%$$
   * **In `component_attribution_matrix.csv` (Step 8):** Identifies `primary_component` as `argmax_g (component_score)` (using **median** $|Z|$ across the 7 components!).
   * **Important Subtlety Caught by Audit:** Because Step 8 ranks by `component_score` (**median**) while Page 4 plots `component_p95` (**P95**) when `Event P95` is chosen, they can disagree on long events! For example, on `E40` (`31 days`), `component_p95` cleanly flags **`Generator_Bearing` at #1 (`22.84`, `54.57%`)**, matching the true Generator Bearing failure, whereas `component_attribution_matrix.csv` (median $|Z|$) flags `Hydraulic` (`1.03` vs Bearing `0.79`)! Furthermore, **for Dashboard Overview (`Subsystem Risk Summary`)**, Transformer ranks #1 (`9` events out of 21 in `component_attribution_matrix.csv`: many are normal control events or cross-coupled heat events).

5. **Verification of the `21.6% Gearbox contribution` on Your Dashboard (`E71`!):**
   * **YES — 100% VERIFIED!** Look at `component_scores.parquet` for **Event `E71`** (`A0`, **Normal** control event) under `Event P95`:
     * `Gearbox`: `2.6802` → `2.6802 / 12.4006 =` **`21.61%` (`21.6%`)**
     * `Generator_Bearing`: `2.0859` → `16.82%`
     * `Mechanical`: `1.9336` → `15.59%`
     * `Generator_Electrical`: `1.8630` → `15.02%`
     * `Hydraulic`: `1.7207` → `13.88%`
     * `Transformer`: `1.3646` → `11.00%`
     * `Power`: `0.7525` → `6.07%`
     * *(Total sum = `12.4006` = 100%)*
   * **What `21.6%` means:** It does **NOT** mean the gearbox is 21.6% broken! Because Page 4 divides each component's P95 Z-score by the sum of all 7 components' P95 Z-scores, the shares **always sum to 100% even on a completely healthy event** like `E71` (`event_p95_score = 0.9832 < 1.0998`)! It simply means that among the **normal minor fluctuations** observed during `E71`, Gearbox channels accounted for `21.6%` of the relative standardized residual magnitude.

6. **Does Attribution Prove Physical Failure? & How It Helps Engineers**
   * **No!** High residual attribution shows *where the statistical deviation is concentrated*, which could be physical friction/lubrication trouble, cooling drift, electrical coupling, or a faulty thermocouple/sensor. It prioritizes **where technicians inspect first** (e.g., on `E40`, `54.6%` on `Generator_Bearing` tells engineers to check bearing grease, cooling fan, and vibration immediately).

7. **Anomaly Detection vs Component Attribution:**
   * **Detection** answers *"IS this event window behaving abnormally overall?"* (`event_p95_score >= 1.0998`).
   * **Attribution** answers *"WHICH subsystem / sensor channels contributed most to that score?"* (valid diagnostic ranking only *after* detection crosses threshold!).

---

# PART 8: EXPLAIN MODEL PERFORMANCE AND ACCURACY

### A. Evaluation Metrics Explained Clearly (With Small Numerical Examples)

Suppose out of `21` events (`11` actual anomalies, `10` actual normal), our Ridge+P95 detector predicts `TP = 10`, `FP = 3`, `TN = 7`, `FN = 1`:

1. **Confusion Matrix:** `2 × 2` table comparing Actual vs Predicted:

| Actual \ Predicted | Predicted Anomaly (`1`) | Predicted Normal (`0`) | Total Actual |
|---|---|---|---|
| **Actual Anomaly (`1`)** | **TP = 10** *(Caught fault)* | **FN = 1** *(Missed `E51_72`)* | **11** |
| **Actual Normal (`0`)** | **FP = 3** *(False alarms: `E92, E25, E38`)* | **TN = 7** *(Cleared `E71, E14...`)* | **10** |

2. **Accuracy:** Fraction of all events classified rightly: $(TP + TN) / (TP + FP + TN + FN) = (10 + 7)/21 = \mathbf{80.95\%}$. *(Misleading when anomalies are rare: predicting "Normal" on everything gets `99%` accuracy on raw rows while catching 0 failures!)*
3. **Precision (PPV):** When the alarm rings, how often is it a real fault? $TP / (TP + FP) = 10 / 13 = \mathbf{76.92\%}$.
4. **Recall / Detection Rate / Sensitivity (TPR):** Out of all real anomalies, how many did we catch? $TP / (TP + FN) = 10 / 11 = \mathbf{90.91\%}$.
5. **False Positive Rate (FPR / False Alarm Rate):** Out of all healthy normal controls, how many triggered false alarms? $FP / (FP + TN) = 3 / 10 = \mathbf{30.00\%}$.
6. **Specificity (True Negative Rate):** Out of all healthy normal controls, how many were correctly left quiet? $TN / (FP + TN) = 1 - \text{FPR} = 7 / 10 = \mathbf{70.00\%}$.
7. **F1 Score:** Harmonic mean of Precision and Recall (penalizes extreme imbalance between them):
   $$F_1 = \frac{2 \times P \times R}{P + R} = \frac{2 \times 0.7692 \times 0.9091}{0.7692 + 0.9091} = \mathbf{0.8333}$$
8. **ROC-AUC (Area Under Receiver Operating Characteristic Curve):** Threshold-free ranking metric measuring probability that a randomly chosen anomaly event gets a higher score than a randomly chosen normal event (`0.5` = random coin flip, `1.0` = perfect separation). Here `ROC-AUC = 0.7909` (approx `87/110` pairs ordered cleanly: note $11 \times 10 = 110$ pairs!).
9. **PR-AUC (Precision-Recall AUC):** Area under Precision vs Recall curve as threshold sweeps from max score to min score. Emphasizes minority anomaly detection quality without credit from abundant True Negatives (`PR-AUC = 0.8283` for Ridge+P95; note Ridge+Persistence has higher `PR-AUC = 0.8918` because top 6 scores are `100%` precision anomalies before first false alarm!).

### B. Full Verified 12-Combination Benchmark ([model_comparison_summary.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/model_comparison_summary.csv))

| Rank | Model | Strategy | ROC-AUC | PR-AUC | Opt. Threshold | Accuracy* | F1-Max | Precision | Detection Rate (Recall) | FAR (FPR) | Specificity* | TP/FP/TN/FN |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **1** | **Ridge** | **`event_p95_score`** | **0.7909** | **0.8283** | **1.0998** | **80.95%** | **0.8333** | **76.92%** | **90.91%** (`10/11`) | **30.0%** (`3/10`) | **70.0%** (`7/10`) | `10 / 3 / 7 / 1` |
| **2** | XGBoost | `persistence_score` | 0.7773 | 0.8354 | 0.0006 | 76.19% | 0.7826 | 75.00% | 81.82% (`9/11`) | 30.0% (`3/10`) | 70.0% | `9 / 3 / 7 / 2` |
| **3** | Ridge | `persistence_score` | 0.7727 | **0.8918** | 0.0010 | 76.19% | 0.7059 | **100.0%** | 54.55% (`6/11`) | **0.0%** (`0/10`) | **100.0%** | `6 / 0 / 10 / 5` |
| **4** | XGBoost | `event_p95_score` | 0.7727 | 0.8026 | 1.0926 | 71.43% | 0.7857 | 64.71% | **100.0%** (`11/11`) | 60.0% (`6/10`) | 40.0% | `11 / 6 / 4 / 0` |
| **5** | DT | `persistence_score` | 0.7545 | 0.8453 | 0.0010 | 76.19% | 0.7619 | 80.00% | 72.73% (`8/11`) | 20.0% (`2/10`) | 80.0% | `8 / 2 / 8 / 3` |
| **6** | DT | `event_p95_score` | 0.7364 | 0.7762 | 1.1804 | 76.19% | 0.7826 | 75.00% | 81.82% (`9/11`) | 30.0% (`3/10`) | 70.0% | `9 / 3 / 7 / 2` |
| **7** | RF | `event_p95_score` | 0.7364 | 0.7732 | 1.1008 | 71.43% | 0.7500 | 69.23% | 81.82% (`9/11`) | 40.0% (`4/10`) | 60.0% | `9 / 4 / 6 / 2` |
| **8** | RF | `persistence_score` | 0.7364 | 0.8004 | 0.0005 | 71.43% | 0.7000 | 77.78% | 63.64% (`7/11`) | 20.0% (`2/10`) | 80.0% | `7 / 2 / 8 / 4` |
| **9** | XGBoost | `event_median_score` | 0.7364 | 0.7870 | 0.6745 | 71.43% | 0.7273 | 72.73% | 72.73% (`8/11`) | 30.0% (`3/10`) | 70.0% | `8 / 3 / 7 / 3` |
| **10**| DT | `event_median_score` | 0.6818 | 0.7577 | 0.5491 | 57.14% | 0.7097 | 55.00% | 100.0% (`11/11`) | 90.0% (`9/10`) | 10.0% | `11 / 9 / 1 / 0` |
| **11**| RF | `event_median_score` | 0.6727 | 0.7402 | 0.5881 | 61.90% | 0.7143 | 58.82% | 90.91% (`10/11`) | 70.0% (`7/10`) | 30.0% | `10 / 7 / 3 / 1` |
| **12**| Ridge | `event_median_score` | 0.6273 | 0.6980 | 0.5812 | 57.14% | 0.7097 | 55.00% | 100.0% (`11/11`) | 90.0% (`9/10`) | 10.0% | `11 / 9 / 1 / 0` |

*\*Accuracy and Specificity computed directly from `(TP+TN)/21` and `TN/(TN+FP)` in `model_comparison_summary.csv`; Dashboard Page 5 shows `Detection Rate`, `FAR`, `Specificity`, `ROC-AUC`, `PR-AUC`, `Max F1`, and `Threshold`.*

### Direct Answers (Questions 1–10 + Denominators)
1. **Best Model:** **Ridge Regression** (`ridge`).
2. **Best Aggregation Strategy:** **Event 95th Percentile** (`event_p95_score`). *(Also note Ridge+`persistence_score` achieves `0%` FAR / `100%` precision if the priority is zero false alarms over missing subtle anomalies!)*
3. **Actual Overall Accuracy (computed from Confusion Matrix):** `17 / 21` = **`80.95%`**. *(Note: `step7` did NOT save an `accuracy` column directly — Dashboard KPIs show `90.9%` **Detection Rate / Recall**, NEVER call `90.9%` overall accuracy!)*
4. **Actual Detection Rate (Recall):** **`90.91%` (`90.9%`)** — denominator is the **`11` independent anomaly events** (`10 / 11` caught; the 1 miss is `E51_72` on `A21` with P95 score `0.9380`).
5. **Actual False Alarm Rate (FPR):** **`30.00%` (`30.0%`)** — denominator is the **`10` normal control events** (`3 / 10` false alarms: `E92` [`1.3875`], `E38` [`1.2197`], `E25` [`1.1401`]).
6. **Actual Specificity:** **`70.00%`** (`7 / 10` normal controls rightly cleared).
7. **Actual ROC-AUC:** **`0.7909`** *(WARNING: Ignore `0.845` written in `PROJECT_REPORT.md` / older dossiers — your official file `best_model_config.json` and Dashboard Page 5 display **`0.7909`**!)*
8. **Actual PR-AUC:** **`0.8283`** *(Again, ignore `0.868` in older report text — actual value in `best_model_config.json` is **`0.8283`**!)*
9. **Actual F1 Score:** **`0.8333`** (`Precision = 0.7692`, `Recall = 0.9091`).
10. **Actual Calibrated Threshold:** **`1.0998`**.

* **Strengths:** Strong recall (`90.9%`) even with strict causal training (`Ridge`), clean dominance of P95 over Median, interpretable score ordering (`ROC-AUC 0.7909` despite 10-min thermal data lacking vibration sensors).
* **Weaknesses:** Only `N=21` events (wide statistical uncertainty), `30%` raw FAR on control windows (partially overlapping margins near `1.10–1.39`), post-hoc threshold tuning across the 21 events in `step7`, and missed `E51_72` gearbox event (`0.9380`).

---

# PART 9: IEEE REFERENCE PAPER ANALYSIS

All 5 full papers physically stored in `literaturepaper/` were inspected directly. *(Additionally, your `ieee_conference_paper.html` & PPTX cite foundational NBM papers [1]–[7] such as Schlechtingen & Santos 2011/2013 and Tautz-Weinert & Watson 2017; we separate what is **verified from the 5 actual PDFs** vs those foundational references.)*

| # | Paper Title & File | Authors & Year | Research Problem | Dataset Used | Algorithm Used | Methodology | Author-Reported Results | Author-Identified Limitations | Specific Idea Adopted in Our Work | How WINDGUARD AI Differs |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | *A SCADA-Data-Driven Condition Monitoring Method of Wind Turbine Generators* (`A_SCADA-Data-Driven...pdf`, IEEE Access) | **L. Wang, S. Jia, X. Yan, L. Ma, J. Fang (2022)** | Early abnormal condition detection & multi-class fault classification of generator bearings | Real SCADA from 3 wind turbines (Case 1 & 2: 1s data; Case 3: 10-min SCADA); 10 SCADA features, 3 bearing fault types (F1, F2, F3) | Cascaded Stacked Auto-Encoder (SAE) + Isolation Forest threshold + **LightGBM** (with Bayesian optimization; compared vs SVM, DT, RF, XGB) | 35 degree-2 polynomial features (`r > 0.8`) → 2 cascaded SAEs → Isolation Forest sets reconstruction error threshold (>30s persistence) → LightGBM classifies F1/F2/F3 | Caught Case 1 ~12h08m early, Case 3 ~9h10m early; LightGBM best classification accuracy & 6× faster training than XGBoost | Focuses only on generator bearing temp overrun faults; needs labelled fault classes after detection for LightGBM supervised classification | Normal-data-only unsupervised anomaly detection + reconstruction/residual vs threshold + wind-speed physics intuition | Uses lightweight supervised regression NBMs (predicting 21 explicit targets) instead of deep black-box SAEs; maps deviations to 7 subsystem groups instead of needing fault labels to train LightGBM |
| **2** | *Wind turbine fault detection and identification using a two-tier machine learning framework* (`literature 1.pdf`, Intelligent Systems with Applications) | **Z. Allal, H. N. Noura, F. Vernier, O. Salman, K. Chahine (2024)** | Handling class imbalance and complexity in diagnosing 5 turbine fault types from SCADA | SCADA data from a wind turbine in SE Ireland (~36% fault rows across MF, GF, FF, EF, AF; ~30–32 selected features) | 13 classifiers (`Bagging`, `Voting`, `CatBoost`, `RF`, `XGB`, `LightGBM`, `MLP`, `DT`, `SVM`, etc.) + **SMOTE** + Tree feature-averaging + **SHAP & LIME** | Separates into **Tier 1** (binary Fault vs Normal) and **Tier 2** (5-class fault diagnosis on faulty samples) vs naive 6-class model; t-SNE & SHAP/LIME validation | Tier 1 Bagging: **95.4% acc / AUC 0.954** (~95% acc); Tier 2 Stacking: ~86% precision, ~84% acc/F1 (up to 91–93% after tuning) | Did not achieve 100% accuracy; only tested 1 balancing method (SMOTE); high ensemble compute demand | Separates detection vs diagnosis (two stages), compares RF/DT/XGB families, motivates explainability before field action | Does supervised NBM regression on normal `status=0` data without needing SMOTE synthetic fault samples; uses LOEO chronological event folds instead of shuffled/balanced sampling |
| **3** | *Explainable artificial intelligence framework for wind turbine fault detection using random forest — Extreme gradient boosting hybrid model* (`literature2.pdf`, Results in Engineering) | **P. Rengasamy, R. Rajesh (2025)** *(Note: paper HTML mistakenly cited 2024!)* | Accurate SCADA fault detection (braking abnormalities) paired with fast real-time local operator explanations | 1-month Indian wind plant SCADA dataset: **11,660 rows**, 22 cols, 4-min sampling (target: `Braked` / `Not Braked`) | Hybrid soft-voting **RF + XGBoost** + SelectKBest (k=10) + SMOTE + **LIME** (compared against LR, KNN, BiLSTM, CNN-GRU, SHAP) | Clean `-73`/`-45` → split 80/20 + 5-fold stratified CV + `RandomizedSearchCV` + Soft Voting RF+XGB + Wilcoxon test + **LIME** (1.2s vs SHAP 6.8s) | **99.7%–99.95% test acc**, **F1 = 0.987–0.997**, MAE/MSE `0.00052–0.003`, ROC-AUC `1.000`, Wilcoxon `p = 0.3173` | Single turbine & only **1 month** of data (misses multi-year seasons); synthetic SMOTE balancing; only binary (`Braked/Not Braked`) state | Compares RF and XGBoost alongside thermal variables (`Nacelle`/`Gearbox Oil Temp`) and emphasizes human-interpretable root cause | Evaluates across **22 months & 5 turbines** (425k unique rows) with LOEO instead of random 80/20 on 1 month of binary braking states (where stationary state flags give ~99.9% accuracy) |
| **4** | *Fault detection in new wind turbines with limited data by generative transfer learning* (`literature 3.pdf`, Energy and AI) | **S. Jonas, A. Meyer (2025)** *(Note: paper HTML mistakenly cited 2024!)* | Unreliable NBMs on newly commissioned turbines or scarce training history (1–8 weeks) | Real 10-min SCADA from **7 substantially different WTs** across wind farms (11 channels, 12h windows = 72 steps) | Deep **Autoencoder NBM** + **CycleGAN (GAN-QP)** generative domain mapping with zero-state and rated-power consistency losses | Truncate target WT training data to 1–8 weeks → CycleGAN translates target SCADA to resemble data-rich source WT → score using source WT's NBM | Outperforms scarce-data NBMs by **+10.3% F1** (1 month) and **+16.8% F1** (2 weeks) on average over 28 pairs | No ground-truth failure labels in dataset (measured threshold similarity against full-data NBM instead); hyperparameter tuning on 1 pair; variable cross-turbine fit | Clear formulation of **NBM framework** ("trained on fault-free operational data; deviation at test time is anomaly score") and handling missing operational regimes | Trains individual **per-turbine Ridge/Tree NBMs** using abundant 1+ year normal baselines on Farm A, plus tests real labelled component failure events (`event_info.csv`), avoiding CycleGAN complexity |
| **5** | *Short-Term Fault Prediction of Wind Turbines Based on Integrated RNN-LSTM* (`Short-Term_Fault_Prediction...pdf`, IEEE Access) | **V. S. B. Rama, S.-H. Hur, J.-M. Yang (2024)** | Sequential short-term fault prediction under stochastic wind without failure logs | 3.5 MW turbine 10-min SCADA (NW Turkey) + **Bladed 5 MW** simulator (dummy faults injected at 163–210 s) | **SOM** + **LSTM-Autoencoder** (outlier/anomaly cleanup) + **RNN-LSTM hybrid** (vs XGBoost, RFR, CIL) + Moving Range SPC charts ($\pm 3\sigma$) | Clean outliers via SOM (`224` removed) & LSTM-AE (`99th pct`) → predict wind speed, gen speed, output power via RNN-LSTM → detect excursions via $3\sigma$ UCL/LCL control chart | 5 MW Bladed: Generator speed $R^2=0.9647$, Wind speed $R^2=0.9290$, Output power CIL slightly better ($R^2=0.9708$); lower gradient decay | Only uses 3 variables (`wind speed`, `gen speed`, `power`); synthetic dummy faults (`163–210s`) on simulator rather than real bearing/gearbox failures; 70/30 split | Z-score / $\pm k\sigma$ statistical process control charting, SOM/baseline cleaning mindset, and benchmarking against RFR and XGBoost | Evaluates **11 real component failures + 10 controls across 21 SCADA targets & 7 subsystems** rather than 3 simulator channels with injected dummy faults |

* *(Plus foundational NBM literature cited in [ieee_conference_paper.html](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/ieee_conference_paper.html) & `Final_Review_(1).pptx` slides 32–33: **Schlechtingen & Santos (2011)** and **Schlechtingen et al. (2013)** established SCADA NBM residual monitoring; **Tautz-Weinert & Watson (2017)** warned against temporal data leakage in SCADA evaluations; **Bangalore & Tjernberg (2015)** & **Zaher et al. (2009)** restricted training strictly to healthy status data.)*

### Research Synthesis (Gaps, Ideas Adopted, What We Built, Closest Paper)
1. **Research Gaps Identified:**
   * Papers 2 & 3 rely on **binary/multi-class fault classification** with random 80/20 splits & SMOTE on tiny/short datasets, risking severe temporal leakage and failing on unseen failure types.
   * Paper 4 handles NBMs well but **lacks labelled real component failures** (`no ground truth`), evaluating similarity instead of real fault detection/false alarm trade-offs.
   * Paper 5 tests injected **simulator dummy faults on only 3 variables**, not multi-subsystem physical degradations.
   * Few works combine **leakage-verified Leave-One-Event-Out validation**, an equal-weighted **7-subsystem attribution hierarchy**, and linear vs tree NBM benchmarking on real labelled failure logs.
2. **Ideas Adopted from Literature:** Condition-conditioned Normal Behaviour Modelling (`Schlechtingen 2011/2013`, `Jonas & Meyer 2025`), strict healthy-data filtering & temporal leakage caution (`Tautz-Weinert & Watson 2017`), residual sigma control-chart scoring (`Rama et al. 2024`), RF & XGBoost comparisons (`Allal 2024`, `Rengasamy & Rajesh 2025`), two-stage detection → diagnosis separation (`Allal 2024`, `Wang 2022`).
3. **What We Implemented Ourselves (`src/`):** Phase 2 fingerprint alignment (`+1 day` offset discovery & 64.5% duplicate elimination), causal Phase 3 feature engineering (`141` features), 21-fold LOEO fold construction with `7`-check verification, 441-model NBM pipeline across 4 model families, component-equalized residual Z-score aggregation (`P95/Median/Persistence`), unified 12-condition evaluation, and the 9-page Streamlit diagnostic UI.
4. **Closest Reference Paper:** **Jonas & Meyer (2025)** (`literature 3.pdf`) is conceptually closest on the **NBM paradigm** (normal-only training + deviation scoring without requiring fault labels), **Wang et al. (2022)** on two-stage normal detection + fault isolation, and historically **Schlechtingen & Santos (2011/2013)** (cited in PPTX/IEEE draft) directly underpins linear/regression NBMs vs neural nets.

---

# PART 10: NOVELTY AND CONTRIBUTION (STRICT HONESTY AUDIT)

### Definitions an Examiner Expects You to Know
* **Research Novelty:** Inventing a brand-new mathematical model, theorem, or fundamentally unattempted paradigm. *(Note: NBM, Ridge regression, Z-scores, and P95 statistics are all established methods — we do **NOT** claim we invented Ridge Regression or NBMs!)*
* **Technical Contribution:** Rigorous engineering execution, domain feature construction, empirical failure/leakage discoveries, and systematic benchmarking under clean methodology.
* **Application-Level Innovation:** Translating raw ML residual outputs into operational maintenance workflows (comparing candidate events vs normal control windows, subsystem breakdown, inspection checklists).
* **System Integration:** Uniting multi-stage data forensics, NBM training, validation, attribution, and an interactive operator dashboard end-to-end.

### Verified Assessment Matrix of Claimed Contributions

| Item | Actually Implemented? | Literature-Adopted vs New? | Our Specific Contribution | Concrete Evidence in Workspace |
|---|---|---|---|---|
| **Multivariate Normal Behaviour Modelling** | **Yes** (441 fits × 4 models = 1,764 models) | Paradigm **adopted** from Schlechtingen (2011/2013) & Jonas & Meyer (2025) | Tailored to **8 conditioning inputs → 21 engineered subsystem targets** per turbine (`status=0`). | [step3_ridge_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_ridge_nbm.py), `ridge_fold_model_meta.csv` |
| **Residual-Based Anomaly Detection & Z-Scores** | **Yes** (`754,155` Ridge / `782,187` tree Z-score rows) | Concept **adopted** (SPC / standard residual Z-scoring) | Training-fold empirical $(\mu, \sigma)$ normalization + **equal-weight across 7 components** (`S_g(t) → H(t)`). | [step45_residuals_zscore.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step45_residuals_zscore.py), [step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py) |
| **P95 Event-Level Aggregation** | **Yes** (`event_scores.parquet`) | Established percentile statistic **adapted** | Empirically benchmarked P95 vs Median vs Persistence across 4 model families, proving P95 gives best separation (`+0.4268` gap). | [model_comparison_summary.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/model_comparison_summary.csv) |
| **LOEO-Based Event Validation** | **Yes** (`21` folds, `147/147` checks) | Protocol principle advocated by Tautz-Weinert & Watson (2017) | Built automated **E51+E72 merge**, Phase 2 `+1 day` fingerprint alignment, `7`-check verification, and **empirical refutation of pre-failure horizon claims** (`10/12` events lack status-0 pre-event rows). *(With honest caveat that DT/RF/XGB use `~ho_mask` and Step 7 tunes threshold globally across 21 events).* | [build_analysis_base.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/build_analysis_base.py), [phase4_step2_loeo_folds.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step2_loeo_folds.py), [pre_failure_observation_analysis.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/pre_failure_observation_analysis.md) |
| **Sensor-to-Subsystem Attribution** | **Yes** (`7` groups × `3` targets = `21`) | **Domain adaptation** of residual grouping | Structured 7-subsystem matrix + channel ranking (`component_scores.parquet`, `component_attribution_matrix.csv`). *(Honesty check: Step 9 does mean abs residual ranking, NOT true SHAP!)*. | [step8_component_attribution.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step8_component_attribution.py), [step9_shap_explanations.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step9_shap_explanations.py) |
| **Integrated SCADA Monitoring Dashboard** | **Yes** (`9` pages running live) | **System Integration** (Streamlit + Plotly) | Clean Fleet Health Overview (`Cards`/`Table`) + live/event-window time-series visualizer + static Maintenance SOP map. | [app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py), [dashboard_components.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/dashboard_components.py) |
| **Event-Level Diagnostic Investigation** | **Yes** (Page 3 & Page 6) | **Application-Level Innovation** | Side-by-side overlay of any anomaly event against a verified normal control baseline (`E71`), explicitly distinguishing ground-truth operator log from model score prediction. | [app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py#L340-L553) |

### Realistic & Academically Defensible Novelty Statement (Speak This Verbatim!)
> *"Our project does not claim to invent Ridge Regression or Normal Behaviour Modelling from scratch. Instead, our **primary technical and engineering contribution** is an **end-to-end, leakage-audited, physics-conditioned wind turbine condition monitoring framework** evaluated strictly at the **independent event level (`21 LOEO folds`)**. Specifically: (1) we uncovered and corrected major benchmark integrity flaws (`64.5%` cross-file duplicates, `+1 day` event offsets, overlapping failure pair `E51_72`, and status-code label leakage) before modelling; (2) we demonstrated empirically across `12` controlled `(model × aggregation)` benchmarks why **$L_2$-regularized Ridge NBM with component-equalized P95 aggregation** outperforms Decision Tree, Random Forest, and XGBoost on smooth thermodynamic SCADA channels (`0.7909` ROC-AUC, `90.9%` Detection Rate); and (3) we integrated **7-subsystem residual attribution and forensic normal-control event comparison (`E71` baseline overlay)** into an operational Streamlit dashboard."*

---

# PART 11: ADVANTAGES, DISADVANTAGES AND REAL-WORLD APPLICATIONS

### 1. Core Engineering Advantages
* **Over Fixed Threshold Monitoring:** Conditions expectations dynamically on `wind_speed_3_avg`, `power_30_avg`, ambient temperature (`sensor_0_avg`), pitch angle, and RPM — preventing summer false alarms and catching winter faults that stay below static ceiling limits.
* **Advantages of Normal Behaviour Modelling (NBM):** Needs **zero fault labels during training** (`status_type_id == 0` only), solving severe fault scarcity and enabling detection of previously unseen failure types.
* **Advantages of Residual-Based Detection:** Cancels common seasonal/load curves (`dT = T_comp - T_amb`, `Actual - Expected`), then puts 21 heterogeneous sensors onto one common $\sigma$-scale via training-fold Z-scores.
* **Advantages of LOEO Validation:** Evaluates entire contiguous multi-day event windows on unseen data (`21` folds), preventing the artificial `99%+` accuracy caused by 10-minute autocorrelation in random row-wise train/test splits.
* **Advantages of Component Attribution:** Groups 21 target channels evenly across `7` physical subsystems (`Gearbox`, `Generator_Bearing`, `Generator_Electrical`, `Hydraulic`, `Mechanical`, `Power`, `Transformer`) instead of issuing a blind alarm.

### 2. Disadvantages & Honest Limitations
* **Dataset Limitations:**
  1. **No Vibration / Acoustic / Hydraulic Pressure Sensors:** Mechanical wear on high-speed bearings and gear teeth must be inferred indirectly from slower thermal signals (`sensor_11–14`, `sensor_41`).
  2. **Small Event Sample Size (`N = 21`):** `11` independent anomalies across 4–5 failure modes (`1` Transformer event `E68`, `2` independent Gearbox events) produce wide Clopper-Pearson confidence intervals and preclude per-fault-class supervised training.
  3. **Fixed-Window Construction (`168.0 h`):** `7` of `12` raw anomalies last exactly `168.0 h`, meaning timestamps act as evaluation windows rather than exact physical fracture timestamps.
  4. **Historical Time Scope (`2021–2023`, Farm A only):** Wind Farm B has no data in the workspace (`phase4_farm_b` absent).
* **Algorithm Limitations:**
  * Ridge assumes linear additive mapping within wind/power bins; extreme ambient temperatures outside training history can still cause mild linear drift.
  * Tree models (`DT/RF/XGB`) suffer from step-function plateaus and lack out-of-range extrapolation, and `RF/XGB` were run with fixed hyperparameters without causal `< event_start` cutoffs in `step3`.
  * Event-level P95 (`> 1.0998`) classifies an entire window retrospectively rather than streaming online persistence alerts.
* **False Alarm Challenge (`30%` FAR = `3/10` normal controls):**
  * With only `10` control events, `3` false alarms (`E92`, `E38`, `E25`) yields `30%`. Two are barely above threshold (`E25 = 1.1401`, `E38 = 1.2197`), while `E92 = 1.3875` shows Transformer thermal excursion (`1.175` median |Z|). Removing that noise requires multi-interval persistence rules or seasonal/solar features.

### 3. Does Our Project Perform True Early Failure Prediction or Historical Anomaly Detection?
**VERDICT FROM SOURCE EVIDENCE ([reports/pre_failure_observation_analysis.md](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/reports/pre_failure_observation_analysis.md)):**  
Our implemented project performs **historical, within-window anomaly detection** — **NOT** true advance failure lead-time prediction (`"predict failure 48 hours before breakdown"`).
* **Why?** Phase 2 analysis proved that for **8 of 12** raw anomaly events, the turbine had *already* entered `status_type_id == 4` a full 7 days before `event_start`, and **10 of 12** have **zero** healthy (`status == 0`) rows in the pre-event prediction window! Bonferroni-corrected Mann-Whitney U tests across `20` sensors at `24h`, `72h`, and `168h` pre-event found **zero statistically significant pre-event precursors**. Honest defense of this boundary makes you look far more rigorous than claiming fake `48h` lead times!

### 4. Historical Evaluation vs Real-Time Deployment & Industrial Infrastructure Needed
* **Why historical evaluation ≠ real-time deployment:** Our Streamlit UI loads precomputed LOEO parquets (`425,023` rows from 2021–2023) where thresholds and event boundaries are already known. Real-time deployment requires streaming ingestion on an unknown open horizon (`t_now`), online artifact persistence (saving fitted scalers, `RidgeCV` weights, and $(\mu_{\text{train}}, \sigma_{\text{train}})$ — currently **not** saved as `.pkl` files), missing/frozen sensor watchdogs, and persistence hysteresis (`3` consecutive 10-min intervals above limit) to curb nuisance dispatch.
* **Infrastructure for Real-World Wind Farm Deployment:** Turbine PLC → OPC-UA / MQTT / Modbus gateway → Historian / Time-Series DB (InfluxDB / TimescaleDB) → Scheduled 10-min Python feature + Ridge scoring microservice → Alert Queue / CMMS work-order API (SAP PM / Maximo) + Control Room Dashboard.
* **Realistic Future Improvements:** (1) Persist fitted per-turbine models (`.joblib`) + live streaming API + 3-step debounce logic; (2) Train `DT/RF/XGB` with strict `time_stamp < event_start` and cross-validated hyperparameters + calibrate $\tau$ strictly out-of-fold on normal controls; (3) Fuse high-frequency vibration & oil debris channels; (4) Transfer learning / domain adaptation (e.g., Jonas & Meyer 2025) for newly installed turbines; (5) Replace global residual share (`step9`) with true local `shap` explanations.

---

# PART 12: DASHBOARD EXPLANATION ([app.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/app.py) & [src/dashboard_components.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/dashboard_components.py))

Notice two cross-cutting facts before explaining the pages:
1. **Top Global Filter Bar** lets you pick `Wind Farm Site`, `Normal Behaviour Model` (`Ridge`, `DT`, `RF`, `XGB`), `Aggregation Strategy` (`Event P95`, `Persistence Score`, `Event Median`), `Turbine Asset` (`A0, A10, A11, A13, A21`), and `Event Window`.
2. **Real vs Placeholder Global Audit:**
   * Top Navbar `"Last Telemetry Sync: 10:42 AM"` & `"System Operational"` = **STATIC HTML**.
   * `"Wind Farm B"` dropdown option = **SIMULATED FALLBACK** (no `phase4_farm_b/` folder exists; clones Wind Farm A and renames `A*` → `B*` in `dashboard_data.py`).

### Page-by-Page Guide (All 9 Pages)

#### 1. Overview (Wind Farm Fleet Health Dashboard)
* **Displays:** (a) 5-metric Fleet Health KPI cards (`5 Turbines`, `Normal`, `Actionable/Anomalous`, `LOEO Recall`, `21 Evaluation Windows`), (b) Ranked Horizontal Bar Chart comparing each turbine's peak anomaly score vs threshold (`1.0998`), (c) Fleet Condition Donut (`Normal` < `0.9τ`, `Warning` `0.9τ–τ`, `Anomalous` ≥ `τ`), (d) Subsystem Risk Summary (event count per leading culprit), (e) Multi-turbine Fleet Anomaly Trend timeline, (f) Toggleable **Turbine Cards Grid** / **Comparison Table**.
* **Data / Model Used:** **Computed**: `event_scores.parquet`, `component_attribution_matrix.csv`, `model_comparison_summary.csv`. **STATIC / HARDCODED WARNING**: In `render_fleet_health_summary()`, `"90.9%"`, `"30.0%"`, and `"≥ 1.0998"` text stay hardcoded even if you switch to DT/XGB; and in `render_turbine_cards_grid()`, `rated_mw="2.0 MW"`, `cur_mw`, `eff`, `avail`, `wind`, and `site` (`North/West/East Cluster`) come from hardcoded `asset_meta` dictionary (`power_30_avg` is normalized 0–1, not MW!).
* **Why Needed / Jury Pitch:** Executive farm-wide situational awareness without drilling into 21 individual event IDs (`A10` ranks highest because of `E40 = 3.7879`).
* **Expected Q:** *"Does Turbine Card Power `1.74 MW` come from real live streaming?"* → Answer honestly: the anomaly scores (`3.7879` etc.) and risk focus come from actual evaluated Phase 4 parquets; rated MW & cluster labels are display metadata summarizing fleet specs since `power_30_avg` is normalized.

#### 2. Live Monitoring
* **Displays:** Condition Status Panel (Turbine & Event, Anomaly Score vs Normal Limit, Margin gauge bar, Primary Subsystem), signal selector (`dT_gbx_brg`, `dT_genbrg_nde`, etc.), Left Chart = **Actual vs Expected Behaviour**, Right Chart = **Standardized Residual Z-Score Timeline** with $\pm 2.5\sigma$ diagnostic bands.
* **Data / Model Used:** **Computed** from `analysis_data/phase4/residuals/<model>/zscored_residuals.parquet` merged with `raw_residuals.parquet` via `load_event_residuals()`, plus `event_scores.parquet` & `component_attribution_matrix.csv`. (**Important Caveat:** Despite being named `"Live Monitoring"`, it renders **precomputed historical held-out event windows**, NOT live MQTT/OPC-UA streaming!).
* **Why Needed / Jury Pitch:** Proves visually how the NBM tracks changing operating load (`predicted` blue dashed line) and isolates genuine mechanical departures (`z_score` red line exceeding $\pm 2.5\sigma$).
* **Expected Q:** *"Is this reading live sensors right now?"* → Explain honestly: no, it replays historical held-out LOEO windows cleanly from Parquet to prove out-of-sample generalization on Wind Farm A (`2021–2023`).

#### 3. Anomaly Events (Historical Event Investigation & Forensic Audit)
* **Displays:** (1) 4-way Filter bar (Turbine, Ground-Truth Type, Subsystem, Classification Result Match/Discrepancy), (2) Event selector & Forensic Dossier Card explicitly separating **Actual Ground Truth** vs **Model Prediction** + *ML Reviewer Axiom*, (3) **Event Timeline** (peak $|Z|$ over time with `2.5σ` warning & `4.0σ` severe lines), (4) **Detection Evidence** (top 8 signals by within-event P95 $|Z|$), (5) **Comparative Overlay vs Normal Control** (e.g., plotting `E40` over `E71` in elapsed hours), (6) Full searchable Audit Register table.
* **Data / Model Used:** **100% Computed** from `event_index_verified.csv`, `event_scores.parquet`, `component_attribution_matrix.csv`, and `zscored_residuals.parquet`. (`E71` is explicitly verified here as Ground Truth `normal`, Score `0.9832` → `Match`).
* **Why Needed / Jury Pitch:** Lets engineers investigate any anomaly or false alarm forensically against physical ground truth (`event_info.csv`) and compare directly against verified healthy behavior (`E71`).
* **Expected Q:** *"Why does `E92` show `DISCREPANCY`?"* → Because Ground Truth is `normal` while P95 score is `1.3875 >= 1.0998` — one of our 3 False Positives (`30%` FAR).

#### 4. Component Analysis
* **Displays:** Horizontal bar chart of **7 Subsystems (`%` share + $|Z|\sigma$)** for the selected event, Primary Contributor callout card, and Top 7 Measurements table.
* **Data / Model Used:** **Computed** from `component_scores.parquet` (dynamically uses `component_p95` when P95 is selected, `component_score` otherwise!), `component_attribution_matrix.csv` (for callout `primary_comp` — remember Step 8 uses **median**, so it can differ from P95 on `E40`!), and `feature_contribution_ranking.csv` (**Note:** `feature_contribution_ranking.csv` is **global across all 21 events**, not filtered dynamically per selected event!).
* **Why Needed / Jury Pitch:** Answers *"Which subsystem should technicians check first?"* and shows exact physical signal evidence (`dT_genbrg_nde = 15.43%` globally).
* **Expected Q:** *"Why does E71 show Gearbox `21.6%` when it's Normal?"* → Shares always normalize to `100%` of relative residual energy, even when overall event score (`0.9832`) stays safely below alarm limit!

#### 5. Model Performance
* **Displays:** Interactive 12-row Benchmark Table (4 models × 3 strategies showing Detection Rate %, FAR %, Specificity %, ROC-AUC, PR-AUC, Max F1, Calibrated Threshold) + Grouped Bar Chart comparing Ridge P95 vs Persistence vs Median.
* **Data / Model Used:** **100% Computed** from [model_comparison_summary.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/model_comparison_summary.csv).
* **Why Needed / Jury Pitch:** Delivers transparent multi-model scientific evidence proving **Ridge + Event P95 (`ROC-AUC = 0.7909`, `F1 = 0.8333`, `Recall = 90.9%`)** beats single Decision Tree (`0.7364`), Random Forest (`0.7364`), and XGBoost P95 (`0.7727`).

#### 6. Event History
* **Displays:** Searchable 21-event LOEO audit log filtered by Turbine Asset & Ground-Truth Label, displaying `Start Time`, `End Time`, `Ground Truth`, `Historical Description`, `Anomaly Score`, `Score Margin` (`score - threshold`), and `System Decision`.
* **Data / Model Used:** **100% Computed** from `event_index_verified.csv` & `event_scores.parquet`.
* **Why Needed / Jury Pitch:** Proves complete historical auditability — shows every single one of the `21` folds (`10 TP`, `3 FP`, `7 TN`, `1 FN`).

#### 7. How It Works
* **Displays:** Clean 5-stage horizontal HTML workflow banner (`SCADA TELEMETRY → NBM MODEL → Z-SCORE RESIDUALS → P95 AGGREGATION → ATTRIBUTION & SOP`).
* **Data / Model Used:** **100% Static UI Diagram**.
* **Why Needed / Jury Pitch:** Visual quick-reference summarizing the end-to-end math pipeline for non-ML stakeholders during presentations.

#### 8. Maintenance Guide
* **Displays:** Condition Status panel + **Maintenance Directive** field checklist card + top SCADA measurements table (`feature_contribution_ranking.csv`).
* **Data / Model Used:** Directive steps come from a **Static Python rule-base** (`guide_map` in `dashboard_components.py` keyed by `primary_comp`), because Wind Farm A contains zero maintenance work-order records; status banner & measurements come from **computed outputs**.
* **Why Needed / Jury Pitch:** Shows how statistical ML alerts become actionable field checklists (oil debris sampling, bearing lubrication, megger resistance test) for technicians.

#### 9. System Configuration
* **Displays:** 4 Data Manifest KPI cards (`Wind Farm A / 425,023 SCADA Rows`, `21 Folds / 11 Anomaly, 10 Control`, `8 Conditioning Features`, `21 Target Signals / 7 Component Groups`).
* **Data / Model Used:** **Static configuration text** in `app.py` reflecting the verified constants of Phases 3 & 4 (not loaded dynamically from `verified_facts.json` — only displays accurately for Wind Farm A!).

---

# PART 13: COMPLETE VIVA PREPARATION (54 LIKELY EXAMINER QUESTIONS & SPEAKING ANSWERS)

### Section A: Basic Project Questions
1. **What is the full objective of WINDGUARD AI?**  
   *Answer:* To detect abnormal operating behaviour in wind turbines from 10-minute SCADA data without needing failure examples during training, standardize multi-sensor deviations into comparable Z-scores, and attribute anomalies to 7 physical subsystems via a 9-page interactive dashboard.
2. **Why choose regression instead of binary classification?**  
   *Answer:* Binary classifiers need large labelled fault datasets across every failure mode, whereas real wind farms rarely log enough failures (`only 11` independent anomalies here across 4–5 modes). Normal Behaviour Regression learns healthy operation (`status == 0`) cleanly and catches *any* departure from physical equilibrium.
3. **Who is the end user and what problem does each dashboard page solve?**  
   *Answer:* Fleet Managers use **Overview** (`Page 1`); Reliability Engineers use **Live Monitoring**, **Anomaly Events**, **Component Analysis**, **Model Performance**, and **Event History** (`Pages 2–6`); Field Technicians use **Maintenance Guide** (`Page 8`).
4. **Can we use this project as a replacement for turbine safety PLC trips?**  
   *Answer:* No. Safety PLC trips execute millisecond emergency braking (`sensor_5 -> 90°`), whereas WINDGUARD AI is a decision-support condition monitoring tool on 10-minute telemetry to guide inspection planning.

### Section B: Wind Turbine & SCADA Questions
5. **What is SCADA data and what sampling interval does your dataset have?**  
   *Answer:* Supervisory Control and Data Acquisition telemetry recorded at strict **10-minute intervals** (`99.94–99.97%` fidelity), summarizing each interval with `_avg`, `_max`, `_min`, `_std`.
6. **How many raw sensors and subsystems exist in Wind Farm A?**  
   *Answer:* `54` documented base signals expand into `81` sensor columns in `85` base columns covering gearbox, generator bearings, 3-phase stator windings, HV transformer, hydraulic pitch group, nacelle/hub controllers, wind, rotor speed, and grid power/electrical metrics.
7. **Does your dataset include high-frequency vibration or hydraulic pressure data?**  
   *Answer:* **No.** Phase 2 sensor mapping confirmed **zero** vibration, acoustic, or hydraulic pressure channels exist; hydraulic faults are tracked indirectly via hydraulic oil temp (`sensor_41_avg`) and pitch standard deviation (`sensor_5_std`).
8. **Why do fixed temperature alarms (`> 75 °C`) fail in wind turbines?**  
   *Answer:* Component temperature tracks ambient weather (`4–41 °C`) and electrical load (`I²R`). A fixed high alarm triggers nuisance trips on hot full-load days and misses cold-weather winter friction faults below ceiling limits.
9. **What do negative values in `power_30_avg` or energy counters (`sensor_44`–`51`) represent?**  
   *Answer:* Parasitic power consumption and reactive power exchange drawn from the grid by auxiliaries, pumps, and heaters while the turbine rotor is idling or stopped.

### Section C: Dataset & Preprocessing Questions
10. **Why are there `1,196,747` rows in Phase 1 vs `425,023` rows in Phase 3?**  
    *Answer:* Each of the `22` CSVs in `datasets/` is an overlapping ~1-year **event window**, not a separate turbine! Phase 1 concatenated them blindly (`1.196M` rows) because a per-file counter (`id`) masked duplicates. Phase 2 (`build_analysis_base.py`) removed `64.49%` overlaps, yielding **`425,023` unique `(turbine, timestamp)` rows**.
11. **What was the `+1 day` timestamp offset bug you discovered in Phase 2?**  
    *Answer:* Events `40` (`A10`) and `71` (`A0`) were shifted by `+1 day` relative to sibling files on those turbines. Uncorrected, `A0` and `A10` looked like separate machines (`7 turbines` instead of `5`). Cross-file 4-sensor fingerprinting detected and aligned the offset to `100.00%` agreement.
12. **Why did you drop `sensor_46` and `sensor_49`?**  
    *Answer:* Both ("Active/Reactive power — generator connected in star") are identically `0.0` across all `1.19M` rows because Wind Farm A turbines run in delta configuration; keeping zero-variance columns wastes dimensions or causes singularities.
13. **How were the missing values (`sensor_14_avg`, `sensor_22_avg`) handled?**  
    *Answer:* Only `7` rows each (`14` cells total out of `425,023` unique rows — `0.002%`) are missing. In Phase 3/4, `scada_unique.parquet` preserves genuine NaNs cleanly, and `Ridge` drops missing target/conditioning rows rather than fabricating values.
14. **Why did you merge Events `51` and `72` into `E51_72`?**  
    *Answer:* Both occur on turbine `A21` in October 2023; Event `72` (`Gearbox failure`) falls completely inside Event `51` (`Gearbox bearings damaged`). Counting them as two events would score the same physical failure twice and artificially inflate recall!

### Section D: Feature Engineering Questions
15. **How many raw vs engineered features exist, and how many enter the model?**  
    *Answer:* Phase 3 starts with `85` columns and engineers **`141` new columns** (`226` total). From those, Phase 4 Step 1 selects **`8` Conditioning inputs ($X$)** and **`21` Health Target channels ($Y$)** (`5` forbidden, `192` kept unlabelled — `226` total).
16. **Why subtract ambient temperature (`dT_gbx_brg = sensor_11_avg - sensor_0_avg`)?**  
    *Answer:* Removes seasonal/day-night ambient temperature swings so the target strictly measures internal **thermal rise above ambient** caused by mechanical friction and electrical heating.
17. **What makes `genbrg_de_minus_nde` and `gbx_brg_minus_oil` special?**  
    *Answer:* They are **self-normalizing differentials** between two physically adjacent probes inside the same assembly, canceling *both* ambient temperature and overall load at once to isolate localized friction heating.
18. **How do you guarantee rolling features (`3h, 24h, 7d`) have no future data leakage?**  
    *Answer:* `phase3_features.py` uses **time-based backward windows** `(T - w, T]`, requires $\ge 75\%$ valid observations (`14 / 108 / 756`) so gaps aren't bridged silently, processes each turbine in strict isolation, and `validation_summary.json` passed bitwise `future_probe_past_unchanged: true`.
19. **Why encode wind direction with `sin` and `cos` instead of raw degrees?**  
    *Answer:* Angles wrap at `360° → 0°` (`359°` and `1°` are `2°` apart physically, but average to `180°`!), so linear arithmetic fails without `sin/cos` projection *(kept in unlabelled features of Phase 3)*.
20. **How is `power_curve_dev` computed without looking into the future?**  
    *Answer:* Uses an **expanding historical mean per `0.5 m/s` wind bin** shifted forward by 1 step (`.expanding().mean().shift(1)`), using only strictly earlier rows of that same turbine (`t' < t`).

### Section E: Machine Learning Algorithm Questions
21. **Which ML models are actually implemented and evaluated in your code?**  
    *Answer:* All four architectures on the diagram are implemented in `src/phase4_step3_*.py`: **Ridge Regression**, **Decision Tree Regressor**, **Random Forest Regressor**, and **XGBoost Regressor**, each producing `441` model fits across `21 folds × 21 targets` and evaluated in Step 7.
22. **Why not use an LSTM or RNN?** *(Explicit Prompt Question!)*  
    *Answer:* First, **pre-failure data reality**: `10/12` events have zero normal rows prior to onset, making sequence-to-failure forecasting ill-posed; second, SCADA thermal state at 10-minute resolution correlates strongly with instantaneous operating conditions (`power, wind, RPM, bins`) + engineered `24h` rolling features, which tabular regression models capture in **milliseconds on CPU** without sequence padding across SCADA gaps (`228h` gap on `A21`) or neural overfitting on `N=21` events.
23. **Why not use an Autoencoder (like Wang et al. 2022 or Jonas & Meyer 2025)?** *(Explicit Prompt Question!)*  
    *Answer:* Autoencoders reconstruct all features simultaneously, so when one bearing overheats, that corruption spreads across the bottleneck latent space and smears reconstruction error onto unrelated channels — hurting root-cause attribution. Separate per-target NBM regressors predict each component from healthy exogenous conditions `X`, cleanly isolating which specific target deviated.
24. **Why not use Isolation Forest as the primary detector?** *(Explicit Prompt Question!)*  
    *Answer:* Isolation Forest flags rare multivariate density outliers globally (including harmless rare extreme winds or unusual benign curtailment states!) without modeling the physics linking input `X → Y`, and provides no directional physical residual (`+186 °C`) for technician diagnosis.
25. **How are Decision Tree, Random Forest, and XGBoost different mathematically?**  
    *Answer:* **Decision Tree** makes one greedy MSE partition (`axis-aligned hyper-rectangles`, high variance); **Random Forest** reduces variance via parallel **bagging** of bootstrap trees (`n_estimators=30, max_depth=5`); **XGBoost** reduces bias via sequential additive gradient boosting on residuals (`g_i, h_i` with `L2/leaf` regularization, `n_estimators=100, lr=0.1`).

### Section F: NBM & Ridge Regression Questions
26. **Why did linear Ridge Regression outperform Random Forest and XGBoost (`0.7909` vs `0.7364` / `0.7727` P95)?** *(Explicit Prompt Question!)*  
    *Answer:* Two complementary reasons: (1) **Thermodynamic smoothness & extrapolation**: conductive/convective thermal equilibria scale smoothly with load and wind (`I²R` & Newton cooling). Tree ensembles build step-function plateaus that overfit turbulent 10-min noise and extrapolate **flat constant leaf values** when test weather/load goes outside training bounds! (2) **Regularization + Implementation rigor**: Ridge tuned $\alpha$ via 5-fold CV per target (`RidgeCV`) with `op_power_bin`/`op_wind_bin` handling nonlinearity, whereas RF/XGB used fixed shallow settings without CV tuning.
27. **What is L2 regularization in Ridge Regression and why does SCADA telemetry need it?**  
    *Answer:* Adding $\alpha \|\beta\|_2^2$ shrinks large weights proportionally. Because `wind_speed_3_avg`, `sensor_18_avg` (gen rpm), `sensor_52_avg` (rotor rpm), and `power_30_avg` are strongly **collinear**, OLS `(XᵀX)⁻¹` becomes ill-conditioned with exploding opposite-signed weights. The $+\alpha I$ diagonal term stabilizes inversion mathematically.
28. **How do you know the NBM has not learned faulty behaviour?** *(Explicit Prompt Question!)*  
    *Answer:* Because `phase4_step3_ridge_nbm.py` asserts `(train_df['status_type_id'] == 0).all()` before fitting, ensuring all training targets come strictly from normal operation rows — **never** `status 3` (curtailed) or `status 4` (fault/stopped) rows, while `status_type_id` itself is excluded from `X`.
29. **What happens if normal training data still contains unlabelled early anomalies?** *(Explicit Prompt Question!)*  
    *Answer:* Phase 2 explicitly proved `13` unlabelled `status=4` episodes exist in `2022`. Filtering `status == 0` removes obvious shutdowns, and if rare mild anomalies remain inside `status=0`: (a) Ridge's high regularization + large training sample (`41k–80k` rows) prevents overfitting a short fault episode, though (b) slight baseline contamination slightly inflates $\sigma_{\text{train}}$ and shifts $\hat{y}$ upward — **which is actually one physical explanation for a minor `FN` (`E51_72` = `0.9380`) or sensitivity limit!** *(Great honest answer!)*
30. **How do you handle unseen operating conditions in deployment?** *(Explicit Prompt Question!)*  
    *Answer:* For rare high/low wind/ambient regimes outside exact training points, **Ridge Regression smoothly extrapolates linearly along the physical trend** (`dT ~ power + ambient`), whereas tree ensembles clip predictions flat to edge leaves. Adding seasonal solar/wind-bin checks would widen robustness further.

### Section G: Residual & Anomaly Detection Questions
31. **Explain the Z-score equation and where $\mu_{\text{train}}, \sigma_{\text{train}}$ come from.**  
    *Answer:* $Z_i(t) = (y_i(t) - \hat{y}_i(t) - \mu_{\text{train},i}) / \sigma_{\text{train},i}$. In Ridge (`step45`), $\mu_{\text{train}}$ (`~0`) and $\sigma_{\text{train}}$ (`ddof=1`) are computed strictly from the **training-fold residuals** for that `(fold, target)` — never from held-out event data!
32. **Why can't we use raw Celsius residuals (`y - ŷ`) across all 21 sensors?**  
    *Answer:* A `+2 °C` residual on `gear_ratio` or `power_curve_dev` is catastrophic, while `+2 °C` on generator stator or transformer windings is routine variance. Dividing by $\sigma_{\text{train}}$ puts Celsius, ratio, pitch std, and normalized power onto a uniform $\sigma$-unit scale.
33. **How are the 21 per-target Z-scores combined into one timestamp score?**  
    *Answer:* In [phase4_step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py), each component averages $|Z|$ over its 3 targets (`S_g(t)`), and then `H(t)` averages `S_g(t)` equally across the 7 component groups (`equal weight per subsystem`).
34. **Why use `P95` instead of `Mean` or `Max` across an event window?**  
    *Answer:* `Median/Mean` misses multi-hour fault bursts buried inside 1–4 week windows (`90% FAR` on Ridge Median); `Max` over-reacts to single-timestamp sensor glitches (like `E71` having one `11.5σ` gear-ratio spike). `P95` captures sustained abnormal excursions while rejecting `<5%` transient glitches.
35. **Walk through Event `E71`: Score `0.9832` vs Threshold `1.0998`.**  
    *Answer:* `E71` on `A0` (`2,017` rows) has 95th percentile composite residual `0.9832 < 1.0998` (`margin = -0.1166`), so the model predicts **`Normal`**, matching its verified ground-truth `normal` control label (`TN`).

### Section H: LOEO Validation Questions
36. **Why is LOEO superior to k-fold cross-validation on rows?**  
    *Answer:* Standard k-fold on shuffled 10-minute rows leaks adjacent timestamps (`10:00` in train, `10:10` in test) due to thermal autocorrelation. LOEO holds out **one contiguous event timeline completely**, forcing generalization to an unseen future/isolated period.
37. **Did ALL 4 models enforce identical causal cutoff (`time_stamp < event_start`)?**  
    *Answer (Critical Audit Truth!):* **No — and we discovered this in our code audit!** `phase4_step3_ridge_nbm.py` strictly enforced `time_stamp < event_start` (`leakage-controlled causal split`), whereas `dt`, `rf`, and `xgb` (`step3_dt/rf/xgb_nbm.py`) used `(~ho_mask)`, which excluded only the held-out event window and included normal rows *after* `event_end`. Even with that slight advantage for tree models, **causal Ridge still beat them all**!
38. **How was the threshold `1.0998` calibrated — is there any threshold leakage?**  
    *Answer (Critical Audit Truth!):* While `ieee_conference_paper.html` described calibrating threshold on control events only, actual [phase4_step7_unified_eval.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step7_unified_eval.py) finds `optimal_threshold = 1.0998` by maximizing F1 on `precision_recall_curve` across all `21` event scores (`y_true`). So threshold-free metrics (`ROC-AUC = 0.7909`, `PR-AUC = 0.8283`) are clean out-of-fold estimates, whereas the cutoff `1.0998` is an in-sample operating point over the 21 events.
39. **Why is training size smaller on Fold 1 (`43,369`) than Fold 21 (`80,723`)?**  
    *Answer:* In expanding-window causal LOEO (`time_stamp < event_start`), earlier events (like `E40` in Dec 2022) only have ~1 year of past 2022 data (`43k` rows), while late 2023 events (`E17` in Nov 2023) have ~22 months of past history (`80.7k` rows).

### Section I: Model Performance Questions
40. **Why is your False Alarm Rate `30%`? Isn't that high?** *(Explicit Prompt Question!)*  
    *Answer:* First, the denominator is only **`10` control events** (`3/10` = `30%`: `E92 = 1.3875`, `E25 = 1.1401`, `E38 = 1.2197` — two sit within `0.12` of threshold!). Second, **asymmetric industrial economics**: missing a real failure can cost `$250k–$400k` (crane + gearbox), vs ~`$1,500` to verify logs/inspect; so high Recall (`90.9%` = `10/11`) is prioritized. Third, switching our already-computed **`Persistence > 2.5σ` strategy on Ridge drops FAR to `0.0%` (`0/10`, `100%` precision)** at `54.5%` recall (`6/11`), showing the tunable sensitivity trade-off!
41. **Why is `90.9%` NOT your overall Accuracy?**  
    *Answer:* `90.91%` (`10/11`) is **Detection Rate / Recall** on the 11 anomaly events alone. **Overall Accuracy** across all 21 events (`(TP+TN)/21 = 17/21`) is **`80.95%`**.
42. **Which exact event was the 1 False Negative (`FN = 1`) in Ridge P95, and why?**  
    *Answer:* **`E51_72`** (Turbine `A21`, `Gearbox bearings damaged / Gearbox failure`), which scored `0.9380` (`< 1.0998`). Because `E51_72` spans `1,673` rows (`~11.6 days`) where subtle gearbox bearing temperature rises occurred only briefly without driving extreme `> 2.5σ` composite excursions across the equal-weighted 7-group average, `H(t)` P95 stayed below `1.0998`. *(Notice `XGB + P95` caught all `11/11`, at the price of `60%` FAR!)*
43. **Wait — why does the PDF project report say `ROC-AUC = 0.845`, while Dashboard Page 5 says `0.7909`?**  
    *Answer:* `0.7909` (`PR-AUC = 0.8283`, `F1 = 0.8333`) in [best_model_config.json](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/best_model_config.json) and Dashboard Page 5 is the **exact verified output of `src/phase4_step7_unified_eval.py`**. The `0.845 / 0.868` numbers in older draft docs were inaccurate/smoothed leftovers and should NOT be quoted.

### Section J: IEEE Research & Novelty Questions
44. **What makes your project different from a conventional SCADA monitoring system or papers like Rengasamy (2025) & Rama (2024)?** *(Explicit Prompt Question!)*  
    *Answer:* Conventional SCADA sets static absolute limits; Rengasamy (2025) runs supervised binary `Braked/Not-Braked` classification on `1` month of shuffled SCADA (`SMOTE`); Rama (2024) injects synthetic dummy faults into a Bladed simulator on only 3 signals. WINDGUARD AI models **21 domain-engineered subsystem targets via condition-conditioned NBM across 22 months of real SCADA + 21 real LOEO events**, exposing data-integrity and pre-failure limitations honestly.
45. **How did you actually use the IEEE papers you put in `literaturepaper/`?**  
    *Answer:* Wang (2022) & Allal (2024) informed decoupling anomaly detection from subsystem diagnosis; Jonas & Meyer (2025) directly mirrors our healthy-only NBM anomaly-scoring formulation; Rama (2024) informed residual $\sigma$-threshold control limits (`2.5σ`) and RF/XGB comparisons; Rengasamy & Rajesh (2025) motivated thermal feature interpretation (`Gearbox / Nacelle Temp`) and fast explainability.
46. **Did you implement real SHAP (`shap.TreeExplainer`) in `phase4_step9_shap_explanations.py`?**  
    *Answer (Honesty Check!):* No. Despite the filename and draft paper text mentioning SHAP, `step9` computes global `mean(|raw_residual|)` percentage contribution across channels without calling the `shap` package. True per-event game-theoretic SHAP is a direct next extension.
47. **What is the strongest genuine contribution of your project?** *(Explicit Prompt Question!)*  
    *Answer:* The **combination of rigorous Phase 2–4 data forensics & causal LOEO methodology** (fixing 64.5% duplicates, `+1 day` offsets, `E51_72` double-counting, and disproving fake pre-failure horizons) **with an interpretable 7-subsystem Ridge NBM (`90.9%` recall) integrated into an interactive investigation dashboard (`E71` control baseline comparison)**.

### Section K: Dashboard & Deployment Questions
48. **Can you predict anomalies if I upload a brand-new live CSV in Streamlit right now?**  
    *Answer:* Not directly yet — the current Streamlit app (`app.py`) reads precomputed Phase 4 LOEO evaluation outputs (`parquet/csv`) so there is zero UI latency and guaranteed out-of-fold scores, while `Clean → Phase3 → Phase4` scripts run the batch pipeline in Python.
49. **Which elements in the Streamlit dashboard are simulated or static placeholders?**  
    *Answer:* Three items: (1) `"Wind Farm B"` clones Farm A's data with `B*` IDs (`phase4_farm_b` doesn't exist); (2) Turbine Cards (`asset_meta`) display `2.0 MW` / cluster labels alongside real scores; (3) `"Last Telemetry Sync: 10:42 AM"` navbar badge and Page 8 SOP text (`guide_map`) are static because no maintenance work-order logs exist in Zenodo Farm A.
50. **Why do Page 3 (`Primary Culprit Subsystem`) and Page 4 (`Main Contributing Components`) sometimes name different components on `E40`?**  
    *Answer:* Page 3 and Page 4's top callout pull `primary_component` from `component_attribution_matrix.csv` (which Step 8 ranks using **median** $|Z|$ = `Hydraulic` on E40), whereas Page 4's horizontal bar chart displays **`component_p95`** when `Event P95` is selected — where `Generator_Bearing` dominates cleanly at **54.6%** (`22.84σ`), matching E40's true failure log!

### Section L: Limitations & Future Scope Questions
51. **Can your system predict a failure 7 days before it occurs?** *(Explicit Prompt Question!)*  
    *Answer:* With this dataset (`Wind Farm A`), **no** — Phase 2 proved `8/12` anomalies are already in `status 4` seven days before `event_start`, and no sensor showed statistically significant pre-event separation after Bonferroni correction. Our validated capability is **within-window anomaly detection and subsystem localization**.
52. **Why can't you quote per-failure-mode accuracy (e.g., "95% on Transformer failures")?**  
    *Answer:* Because there is only **1** Transformer failure (`E68`) and **2** Generator Bearing failures (`E0, E40`). Only aggregate detection (`10/11` anomalies, `7/10` controls) is meaningful, with exact binomial confidence intervals needed.
53. **If you deploy on a brand-new turbine tomorrow with only 2 weeks of data, what happens?**  
    *Answer:* Our Ridge model trains on single-turbine history (`min 20,940` clean rows in Fold 1); with just 2 weeks (`~2,016` rows), sparse seasonal coverage will hurt accuracy — which is exactly why Jonas & Meyer (2025) proposed transfer learning / CycleGAN domain adaptation for future work!
54. **What are your top 3 concrete engineering upgrades for Phase 5?**  
    *Answer:* (1) Serialize fitted scaler + Ridge models (`.joblib`) + build real-time Kafka/MQTT scoring endpoint with 30-min debounce filter; (2) Upgrade DT/RF/XGB to strict `< event_start` causal splits + nested out-of-fold threshold calibration on normal controls only; (3) Fuse SCADA thermal residuals with high-frequency vibration & oil debris sensors + real `shap` library attributions.

---

# PART 14: TEAM LEADER PRESENTATION SCRIPT

### Complete Speaking Flow (~5–6 Minutes Total, Clear Spoken English with Accurate Terms)

#### 1. 90-Second Opening Introduction
> *"Good morning respected examiners. I am Haritha, Team Leader, alongside my teammates Lekha and Komeshwari. Our project is **WINDGUARD AI — AI-Based Predictive Maintenance of Wind Turbines Using SCADA Data**.*  
> *Wind turbines run continuously in tough environments, where unexpected failures in gearboxes, bearings, transformers, or hydraulic pitch systems cause expensive crane rentals and weeks of downtime. Every modern turbine already records 10-minute SCADA sensor logs, but standard wind farm alarms use fixed limits—like 'alert if temperature exceeds 75°C'—which trigger false alarms in hot summer peaks and miss slow friction in cold winter winds.*  
> *To solve this, we built **WINDGUARD AI**. Instead of training a black-box failure classifier on a handful of failures, we implemented a **Normal Behaviour Model (NBM)** trained strictly on healthy operation (`status_type_id = 0`). It predicts expected component behavior from 8 operating conditions, converts the errors into training-standardized Z-scores across 21 target channels grouped into 7 subsystems, and aggregates each event via its 95th percentile (`P95`). Evaluated on `425,023` deduplicated SCADA records from 5 turbines across **21 Leave-One-Event-Out validation folds**, regularized **Ridge Regression + P95** achieves a **90.9% Detection Rate (`10/11` failures caught)**, **`0.7909` ROC-AUC**, and **80.95% overall event accuracy** while pinpointing contributing subsystems in an interactive 9-page dashboard."*

#### 2. Problem Statement → Existing System → Proposed System
> *"The problem is simple: how do we detect abnormal mechanical and thermal behaviour early without high false alarms or extra vibration hardware? **Existing systems** rely on reactive breakdowns, fixed calendar servicing, manual log checks, or static SCADA threshold alarms—all of which ignore changing wind speeds and ambient weather. Some academic papers try deep fault classifiers, but random 80/20 splits on 10-minute time-series leak adjacent timestamps and fail on rare fault types. Our **proposed system** models healthy physics first, tracks residual Z-score departures, tests strictly at the event level via LOEO-CV, and ranks subsystem contributions to guide inspection."*

#### 3. Dataset Explanation (Before & After Audit)
> *"We use the public Zenodo **Wind Farm A** benchmark: 22 CSV files covering 5 turbines (`A0, A10, A11, A13, A21`) over nearly two years (`2021–2023`) at 10-minute resolution. During Phase 2 auditing (`build_analysis_base.py`), we caught two major traps inside the raw files: **64.5% duplicate rows** across overlapping event windows (`1.19M` raw → `425,023` unique observations), and a **`+1 day` timestamp offset** in Events 40 and 71. We also merged two overlapping gearbox failure logs (`E51` and `E72` on `A21`) into one independent event **`E51_72`**, leaving **`21` independent events** (`11` anomalies across Hydraulic, Gearbox, Generator Bearing, and Transformer, plus `10` verified healthy control windows)."*

#### 4. Architecture Diagram Walkthrough (Point Block-by-Block!)
* **Pointing at `INPUT`:** *"Raw 10-minute SCADA CSVs and event metadata enter cleanly here."*
* **Pointing at `DATA PREPARATION`:** *"Three sub-steps (`build_analysis_base.py` & `phase3_features.py`): we remove 64.5% duplicates and fix the 1-day clock offset, analyze event availability (confirming we do within-window detection because 10/12 anomalies lack healthy pre-event rows), and engineer **141 causal backward-only features**—such as temperature rises above ambient ($\Delta T$), bearing differentials, power-curve deviations, and 3h/24h/7d rolling trends—giving **226 columns**."*
* **Pointing at `LOEO-CV` → `NBM`:** *"On the right, `phase4_step2_loeo_folds.py` creates 21 Leave-One-Event-Out folds filtered to healthy `status = 0` data only. Four regression families—**Ridge Regression**, **Decision Tree**, **Random Forest**, and **XGBoost**—learn how 8 operating conditions drive 21 target channels across 441 models per family."*
* **Pointing at `EXPECTED` → `RESIDUAL`:** *"Each model predicts healthy baseline values, and `step45` subtracts Expected from Actual and normalizes using training-fold mean $\mu_{\text{train}}$ and std $\sigma_{\text{train}}$ into Z-scores."*
* **Pointing at `ANOMALY SCORING` → `Anomalous?`:** *"In `step6`, we take $|Z|$, average equally across the 7 subsystem groups so 3-sensor groups don't drown out smaller ones, and aggregate over the event window using `P95` (95th percentile). If the score crosses our threshold `1.0998`, it flags Anomaly; otherwise Normal."*
* **Pointing at `OUTPUT / EVALUATION`:** *"Step 7 benchmarks all 12 `(model × strategy)` pairs, Step 8 builds the 7-subsystem attribution matrix, and Streamlit renders everything cleanly."*

#### 5. Algorithm Explanation
> *"Notice **Ridge Regression** won (`0.7909` ROC-AUC vs `0.7364` Random Forest and `0.7727` XGBoost P95). Why did linear Ridge beat tree ensembles? Because machine heating follows smooth thermodynamics (`I²R` electrical heating and convective cooling), whereas wind speed, RPM, and power are heavily collinear. Ridge's $L_2$ penalty stabilizes collinear weights and extrapolates smoothly along physical curves, while tree models create blocky step-functions that overfit 10-minute turbulence and plateau at unseen weather bounds."*

#### 6. Dashboard Demo Flow (`app.py`)
> *"Switching to our live dashboard: On **Overview**, we see fleet health across all 5 turbines (`A10` stands out from `E40`), the `0.98–3.79` ranked comparison vs threshold `1.0998`, and Assets Cards/Table. Moving to **Live Monitoring** on `E40` (`dT_genbrg_nde`), notice the blue dashed expected curve stays flat while the actual NDE bearing temperature jumps to `+199 °C` above ambient (`Z = +19.8σ`). On **Anomaly Events**, we show **E71** (`Normal` ground truth, P95 `0.9832 < 1.0998`, classified Normal) and overlay any event directly against `E71`! On **Component Analysis**, `E40` isolates `Generator Bearing` (`54.6%` under P95). On **Model Performance**, you can audit all 12 `(model × strategy)` experiments, and **Maintenance Guide** maps subsystems to inspection checklists."*

#### 7. Results, Advantages, Limitations, Novelty & Conclusion
> *"In summary: Ridge + P95 detects **10 of 11** anomalies (**90.9% Recall**, **`0.8333` F1**, **`80.95%` event accuracy**, **`0.7909` ROC-AUC**) with a **30% (`3/10`) raw control false alarm rate**—which is an asymmetric cost trade-off since a missed gearbox costs `$250k+` vs minor inspection costs, and Ridge Persistence even offers a `0% FAR` operating mode. Honestly stated limitations include `N = 21` small event sample size, absence of vibration sensors, lack of pre-event normal rows preventing multi-day lead-time regression, and precomputed offline evaluation rather than streaming model `.pkl` deployment. Our contribution is an honest, leakage-audited, physics-conditioned SCADA pipeline linking event-level ML directly to forensic investigation. Thank you—we welcome your questions."*

---

# PART 15: FINAL TECHNICAL AUDIT (CLAIMS VS CODE/DATA TRUTH + CONTRADICTIONS)

### Comprehensive Verification Table

| Claim / Topic | Evidence Verified in Code / Data | Audit Status | What You Should Say in Viva |
|---|---|---|---|
| **Implemented Algorithms** (`Ridge, DT, RF, XGB`) | All 4 exist in [src/phase4_step3_ridge_nbm.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step3_ridge_nbm.py), `_dt_nbm.py`, `_rf_nbm.py`, `_xgb_nbm.py` → `441` fits each (`782,187` preds each) in [model_comparison_summary.csv](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/model_comparison_summary.csv). | **IMPLEMENTED (with nuance)** | *"All 4 models are trained (`441` fits each). Ridge used 5-fold `RidgeCV` & strict causal `< event_start`; DT used 3-fold depth CV; RF (`30` trees) & XGB (`100` trees) used fixed hyperparameters and `~ho_mask`."* |
| **Model Evaluation Count** | `4 models × 3 strategies = 12` combinations evaluated across `21` folds in [phase4_step7_unified_eval.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step7_unified_eval.py). | **VERIFIED** | *"12 `(model × strategy)` benchmarks across 21 independent LOEO events."* |
| **Dataset Counts** | Raw CSVs = `1,196,747` rows (`22` files, `64.5%` overlap). Phase 2/3 deduplicated = **`425,023` rows** × `226` cols across `5` turbines (`A0, A10, A11, A13, A21`), **`21` folds (`11` anomaly, `10` normal)**. | **VERIFIED** | Cite **`425,023` unique observations** (`1.19M` was raw overlapping windows) and **`21` independent events** (`51+72` merged). |
| **Accuracy & Metrics (Best Config)** | [best_model_config.json](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/analysis_data/phase4/evaluation/unified/best_model_config.json): Ridge + P95: **`ROC-AUC = 0.7909`**, **`PR-AUC = 0.8283`**, **`F1 = 0.8333`**, `Precision = 0.7692`, **`Recall = 90.91%` (`10/11`)**, **`FAR = 30.0%` (`3/10`)**, `Accuracy = 80.95%` (`17/21`). | **CONTRADICTION FLAGGED** | Quote **`0.7909` ROC-AUC / `0.8283` PR-AUC / `90.9%` Detection Rate / `80.95%` Accuracy**. Disavow `0.845 / 0.868` in older draft report! |
| **Threshold Calculation (`1.0998`)** | [phase4_step7_unified_eval.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step7_unified_eval.py) lines 48–54 picks `optimal_threshold` at `argmax(f1_scores)` along `precision_recall_curve` over all `21` events jointly. | **CONTRADICTION FLAGGED** | Admit honestly: threshold `1.0998` maximizes F1 on the 21 event scores rather than per-fold control-only calibration; ROC/PR-AUC are threshold-free. |
| **P95 Observation & Event Formula** | [phase4_step6_event_scores.py](file:///c:/Users/harit/Downloads/WIND_TURBINE_DATASET/src/phase4_step6_event_scores.py): component-mean `abs(z)` → equal-weight mean across 7 components `H(t)` → `np.percentile(H(t), 95)`. | **CONTRADICTION FLAGGED** | Report uses `max_i Z_i(t)` in pseudo-code, which is **wrong**! Explain the exact equal-component mean `H(t)` + P95 implemented in `step6`. |
| **Subsystem Attribution & "SHAP"** | Step 8 computes `median(|z|)` per group (matrix); UI Page 4 uses `component_p95`; Step 9 (`phase4_step9_shap_explanations.py`) computes global `mean(|raw_residual|)` % — **no `shap` library import**! | **CONTRADICTION FLAGGED** | Do **not** claim Shapley game-theory `shap` values are computed; say it's **magnitude-based residual attribution** (`|Z|` per subsystem & `mean|r|` channel ranking). |
| **Feature Engineering** | `phase3_features.py` generates `141` causal features (`226` total cols). Phase 4 uses **`8 CONDITIONING` (`X`)** and **`21 TARGET` (`Y`)** (`3 × 7`). | **CONTRADICTION FLAGGED** | Quote the exact `8 X` & `21 Y` from `step1` (NOT `sensor_1/2/31` or raw targets erroneously printed in `PROJECT_REPORT.md` Tables 4.1–4.2!). |
| **LOEO Causal Cutoff** | Ridge enforces `time_stamp < event_start`; `DT, RF, XGB` use `(~ho_mask)` allowing future normal rows after `event_end`, and generic `step45` assumes `mu=0, sigma=RMSE`. | **PARTIAL GAP FOUND** | Highlight that **Ridge** followed strict forward causality (`t < event_start`) and exact empirical `mu/sigma`, while noting the `~ho_mask` quirk in DT/RF/XGB scripts. |
| **Live Real-Time vs Historical Deployment** | Zero `.pkl` or `.joblib` files exist in workspace (`*.pkl: []`). UI (`app.py`) reads precomputed Phase 4 parquets. `"Wind Farm B"` clones Farm A; Turbine card MW/efficiency & navbar `"10:42 AM"` & SOP guide are static. | **HISTORICAL / STATIC UI** | Call it an **offline LOEO condition-monitoring prototype dashboard**, NOT live MQTT streaming, and confirm only Wind Farm A exists. |
| **Contributions vs IEEE PDFs** | Foundational NBM / Z-score / LOEO concepts match literature (`Schlechtingen 2011/2013`, `Tautz-Weinert 2017`, `Jonas 2025`, `Wang 2022`). Note `ieee_conference_paper.html` mis-cited `Jonas & Meyer` & `Rengasamy & Rajesh` as `2024` instead of `2025`! | **ADOPTED + INTEGRATED** | Frame contribution as rigorous leakage/quality forensic engineering, fair 12-condition benchmarking, equal-subsystem attribution, and dashboard integration. |

### Master Contradictions Checklist (Never Repeat These Old Document Mistakes!)
1. **Report / Defense Dossier (`0.845` ROC-AUC / `0.868` PR-AUC / Table 6.3 fake E0/E40 shares)** vs **Code (`0.7909` ROC-AUC / `0.8283` PR-AUC / real E40 Bearing `54.6%` P95)**: Always trust `best_model_config.json` and Dashboard Page 5 (`0.7909`).
2. **`PROJECT_REPORT.md` Tables 4.1–4.2 & Pseudocode (`max Z_i(t)`, `max(0, Z)^2` energy, wrong conditioning cols `sensor_1/2/31`)** vs **Code (`step1`, `step6`, `step8`)**: Always follow `step1` conditioning list (`sensor_0_avg`, `wind_speed_3_avg`, `sensor_5_avg`, `sensor_18_avg`, `power_30_avg`, `sensor_52_avg`, `op_power_bin`, `op_wind_bin`) and `step6` equal-component mean `H(t)`.
3. **`ieee_conference_paper.html` claims (`5-fold CV for all 4`, `control-only threshold calibration`, `SHAP for RF/XGB`, `preliminary attribution matches every failure mode`, `Jonas/Rengasamy 2024`)**: Disproved in code — only Ridge uses 5-fold CV, `step7` optimizes threshold across all 21 events, `step9` doesn't import `shap`, `component_attribution_matrix` uses medians (making Transformer lead 9/21 rows, even on `E22`/`E45`/`E10`), and both Elsevier PDFs are `2025`.
4. **PPTX Slides 5/12/21 & Dashboard UI (`"Wind Farm B"`, `"Last Telemetry Sync: 10:42 AM"`, `"1.74 MW / 2.0 MW"`, `"90.9%"` KPI badge fixed across models)**: Wind Farm B doesn't exist on disk; MW & sync badges are UI display framing.
5. **Pre-Failure Lead Time (`48h` early prediction in old audit/dossiers)** vs **Verified Phase 2 Evidence (`pre_failure_observation_analysis.md`)**: Pre-event healthy data is absent in `10/12` anomalies, so the implemented system validates **within-event anomaly detection**, not $N$-hour prognostic forecasting.
