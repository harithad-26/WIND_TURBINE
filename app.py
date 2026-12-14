"""
WINDGUARD AI — WIND TURBINE CONDITION MONITORING DASHBOARD (app.py)
===================================================================
Enterprise-Grade Industrial AI Dashboard for Wind Turbine Condition Monitoring
and Explainable Anomaly Detection.
"""
import streamlit as st
import pandas as pd
import numpy as np
import textwrap
from pathlib import Path

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="WINDGUARD AI — Industrial Condition Monitoring",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. IMPORTS & DESIGN SYSTEM INJECTION
# -----------------------------------------------------------------------------
from src.dashboard_data import (
    MODEL_MAP, STRATEGY_MAP, REVERSE_STRATEGY_MAP,
    load_best_config, load_model_comparison, load_event_index, load_loeo_folds,
    load_event_scores, load_component_scores, load_attribution_matrix,
    load_feature_ranking, load_event_residuals
)
from src.dashboard_components import (
    inject_custom_css, render_top_navbar, render_fleet_kpis, render_top_filter_bar,
    render_condition_status_panel, plot_component_attribution_percentage,
    plot_actual_vs_expected, plot_zscore_residuals, plot_anomaly_trend,
    plot_aggregation_comparison, render_feature_contribution_table,
    render_maintenance_recommendation,
    render_fleet_health_summary, plot_turbine_health_comparison,
    plot_fleet_condition_distribution, plot_subsystem_risk_summary,
    plot_fleet_anomaly_trend, render_turbine_comparison_table,
    render_turbine_cards_grid,
    render_event_investigation_summary, plot_event_timeline,
    plot_detection_evidence_chart, plot_event_comparison_scada
)

import importlib
import src.dashboard_components as dbc
importlib.reload(dbc)

# Inject Enterprise CSS Design System (#F6F8FA background, white cards, subtle shadows)
dbc.inject_custom_css()

# -----------------------------------------------------------------------------
# 3. ENTERPRISE SIDEBAR NAVIGATION
# -----------------------------------------------------------------------------
st.sidebar.html("""
<div style="padding: 2px 0 10px 0; border-bottom: 1px solid #1e293b; margin-bottom: 8px;">
    <div style="font-size: 16px; font-weight: 800; color: #ffffff; letter-spacing: -0.2px;">⚡ WINDGUARD AI</div>
    <div style="font-size: 10px; font-weight: 700; color: #38bdf8; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 2px;">Condition Monitoring</div>
</div>
<div class="sidebar-section-header">MAIN NAVIGATION</div>
""")

nav_overview = "Overview"
nav_live     = "Live Monitoring"
nav_anomaly  = "Anomaly Events"
nav_comp     = "Component Analysis"
nav_model    = "Model Performance"
nav_history  = "Event History"
nav_how      = "How It Works"
nav_maint    = "Maintenance Guide"
nav_system   = "System Configuration"

NAV_ITEMS = [
    (nav_overview, ":material/dashboard:"),
    (nav_live,     ":material/bolt:"),
    (nav_anomaly,  ":material/warning:"),
    (nav_comp,     ":material/tune:"),
    (nav_model,    ":material/bar_chart:"),
    (nav_history,  ":material/history:"),
    (nav_how,      ":material/info:"),
    (nav_maint,    ":material/build:"),
    (nav_system,   ":material/settings:"),
]

valid_pages = [item[0] for item in NAV_ITEMS]

if "selected_page" not in st.session_state:
    st.session_state["selected_page"] = nav_overview
else:
    # Normalize if previous session state had unicode glyph prefixes
    curr = st.session_state["selected_page"]
    if "  " in curr:
        curr = curr.split("  ")[-1].strip()
    if curr not in valid_pages:
        curr = nav_overview
    st.session_state["selected_page"] = curr

for idx, (label, icon_name) in enumerate(NAV_ITEMS):
    is_active = (st.session_state["selected_page"] == label)
    if st.sidebar.button(
        label,
        key=f"nav_btn_{idx}",
        type="primary" if is_active else "secondary",
        use_container_width=True
    ):
        st.session_state["selected_page"] = label
        st.rerun()

selected_page = st.session_state["selected_page"]

# Render Compact Top Header Bar
render_top_navbar(selected_page)

# -----------------------------------------------------------------------------
# 4. GLOBAL FILTER BAR & DATA RESOLUTION
# -----------------------------------------------------------------------------
selected_farm, model_key, selected_model_name, strategy_key, selected_strategy_name, selected_turbine, selected_event, event_scores_df = render_top_filter_bar(
    MODEL_MAP, STRATEGY_MAP, load_event_scores
)

# Load metadata & models
best_cfg = load_best_config(selected_farm)
event_index_df = load_event_index(selected_farm)
loeo_df = load_loeo_folds(selected_farm)

# Retrieve decision threshold dynamically
threshold_val = float(best_cfg.get("optimal_threshold", 1.0998)) if (model_key == "ridge" and strategy_key == "event_p95_score") else 1.0998
comp_summary = load_model_comparison(selected_farm)
if not comp_summary.empty:
    matched = comp_summary[(comp_summary["model"] == model_key) & (comp_summary["strategy"] == strategy_key)]
    if not matched.empty:
        threshold_val = float(matched.iloc[0]["optimal_threshold"])

# Active Event Calculations
ev_row = event_scores_df[event_scores_df["independent_event_id"] == selected_event] if not event_scores_df.empty else pd.DataFrame()
if not ev_row.empty and strategy_key in ev_row.columns:
    ev_score = float(ev_row.iloc[0][strategy_key])
    ev_label = str(ev_row.iloc[0]["event_label"])
else:
    ev_score = 0.0
    ev_label = "normal"
    
score_margin = ev_score - threshold_val
is_abnormal = ev_score >= threshold_val

attr_df = load_attribution_matrix(model_key)
ev_attr = attr_df[attr_df["independent_event_id"] == selected_event] if not attr_df.empty else pd.DataFrame()
primary_comp = str(ev_attr.iloc[0]["primary_component"]) if not ev_attr.empty and "primary_component" in ev_attr.columns else "Generator_Bearing"
feat_rank_df = load_feature_ranking(model_key, selected_farm)

# Active System Badge in Sidebar Footer
st.sidebar.markdown(textwrap.dedent(f"""\
<div style="margin-top: 16px; padding: 10px; background-color: #1e293b; border-radius: 0px; font-size: 11px; color: #94a3b8;">
    <div style="font-weight: 700; color: #f8fafc; margin-bottom: 2px;">ACTIVE SYSTEM CONFIG</div>
    <div><b>Model:</b> {selected_model_name}</div>
    <div><b>Agg:</b> {selected_strategy_name}</div>
    <div><b>Threshold:</b> <code style="color: #38bdf8;">{threshold_val:.4f}</code></div>
</div>
"""), unsafe_allow_html=True)


# =============================================================================
# PAGE 1: OVERVIEW / WIND FARM FLEET HEALTH DASHBOARD
# =============================================================================
if selected_page == nav_overview:
    # Prepare Fleet-Level Health Metrics and Aggregations across all monitored turbines
    attr_matrix_all = load_attribution_matrix(model_key, selected_farm)
    
    # Merge event scores with attribution information
    if not event_scores_df.empty:
        if not attr_matrix_all.empty and "primary_component" in attr_matrix_all.columns:
            fleet_merged = event_scores_df.merge(
                attr_matrix_all[["independent_event_id", "primary_component", "primary_component_score"]],
                on="independent_event_id",
                how="left"
            )
        else:
            fleet_merged = event_scores_df.copy()
            fleet_merged["primary_component"] = "N/A"
            fleet_merged["primary_component_score"] = 0.0
            
        all_turbines = sorted(fleet_merged["turbine_uid"].unique().tolist())
        total_turbines = len(all_turbines)
        total_events = len(fleet_merged["independent_event_id"].unique())
        
        # Build individual turbine summary metrics (latest vs peak evaluated states)
        turb_summary_list = []
        for t_uid in all_turbines:
            t_events = fleet_merged[fleet_merged["turbine_uid"] == t_uid]
            if "event_start" in t_events.columns:
                t_latest = t_events.sort_values("event_start").iloc[-1]
            else:
                t_latest = t_events.iloc[-1]
                
            # Highest/peak severity event for this turbine
            t_peak = t_events.loc[t_events[strategy_key].idxmax()]
            
            # Use current evaluation representation (peak event risk score across observation windows)
            score_val = float(t_peak[strategy_key])
            margin_val = score_val - threshold_val
            
            # Condition classification:
            # - Anomalous: score >= threshold_val
            # - Warning: score >= 0.90 * threshold_val and < threshold_val
            # - Normal: score < 0.90 * threshold_val
            if score_val >= threshold_val:
                condition_label = "Anomalous"
            elif score_val >= (0.90 * threshold_val):
                condition_label = "Warning"
            else:
                condition_label = "Normal"
                
            primary_comp_name = str(t_peak.get("primary_component", "Transformer")).replace("_", " ")
            if primary_comp_name == "nan" or not primary_comp_name:
                primary_comp_name = "Transformer"
                
            turb_summary_list.append({
                "turbine_uid": t_uid,
                "score": score_val,
                "score_str": f"{score_val:.4f}",
                "threshold": threshold_val,
                "threshold_str": f"{threshold_val:.4f}",
                "condition": condition_label,
                "primary_subsystem": primary_comp_name,
                "evaluation_status": "Evaluated (LOEO Fold)",
                "events_monitored": len(t_events),
                "score_margin": margin_val,
                "score_margin_str": f"{margin_val:+.4f}"
            })
            
        turb_summary_df = pd.DataFrame(turb_summary_list)
        
        # Count condition categories
        normal_count = int((turb_summary_df["condition"] == "Normal").sum())
        warning_count = int((turb_summary_df["condition"] == "Warning").sum())
        anomalous_count = int((turb_summary_df["condition"] == "Anomalous").sum())
    else:
        total_turbines = 5
        normal_count = 0
        warning_count = 0
        anomalous_count = 5
        total_events = 21
        turb_summary_df = pd.DataFrame()
        fleet_merged = pd.DataFrame()

    # -------------------------------------------------------------------------
    # 1. FLEET HEALTH SUMMARY (5 KPI CARDS ROW)
    # -------------------------------------------------------------------------
    render_fleet_health_summary(
        total_turbines=total_turbines,
        normal_count=normal_count,
        warning_count=warning_count,
        anomalous_count=anomalous_count,
        total_events=total_events
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # -------------------------------------------------------------------------
    # 2 & 3. TURBINE HEALTH COMPARISON & FLEET CONDITION DISTRIBUTION
    # -------------------------------------------------------------------------
    col_comp, col_dist = st.columns([6, 4])
    with col_comp:
        fig_turb_comp = plot_turbine_health_comparison(turb_summary_df, threshold_val)
        st.plotly_chart(fig_turb_comp, use_container_width=True)
        
    with col_dist:
        fig_dist = plot_fleet_condition_distribution(normal_count, warning_count, anomalous_count)
        st.plotly_chart(fig_dist, use_container_width=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # -------------------------------------------------------------------------
    # 4 & 5. SUBSYSTEM RISK SUMMARY & FLEET ANOMALY TREND
    # -------------------------------------------------------------------------
    col_risk, col_trend = st.columns([4, 6])
    with col_risk:
        fig_subsystem = plot_subsystem_risk_summary(attr_matrix_all)
        st.plotly_chart(fig_subsystem, use_container_width=True)
        
    with col_trend:
        fig_fleet_trend = plot_fleet_anomaly_trend(fleet_merged, strategy_key, threshold_val)
        st.plotly_chart(fig_fleet_trend, use_container_width=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # -------------------------------------------------------------------------
    # 6. TURBINE PERFORMANCE & CONDITION ASSET VIEW (CARDS & TABLE)
    # -------------------------------------------------------------------------
    st.markdown("<br>", unsafe_allow_html=True)
    c_title, c_toggle = st.columns([7, 3])
    with c_title:
        st.markdown("<div style='font-size:18px; font-weight:800; color:#0f172a;'>Turbine Performance & Asset Health</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:12px; color:#64748b; margin-top:-2px;'>Multi-asset operational condition comparison across Wind Farm A</div>", unsafe_allow_html=True)
    with c_toggle:
        view_mode = st.radio("Display View", ["Cards", "Table"], horizontal=True, label_visibility="collapsed")
        
    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
    
    if view_mode == "Cards":
        render_turbine_cards_grid(turb_summary_df)
    else:
        render_turbine_comparison_table(turb_summary_df)
    
    # Technical information note for reviewer
    with st.expander("🔬 Reviewer Technical Note — Fleet-Level Synthesis"):
        st.markdown(textwrap.dedent(f"""\
        - **Fleet Scope:** Full wind farm aggregation across {total_turbines} utility-scale assets evaluated on {total_events} out-of-fold LOEO windows.
        - **Condition Classification:** Evaluated against calibrated threshold limit `τ = {threshold_val:.4f}`. Warning envelope defined as `0.90 × τ` to `1.00 × τ`.
        - **Subsystem Deviation Mapping:** Root-cause subsystem attributions are extracted directly from the multi-sensor standardized residual matrix.
        - **Individual Asset Deep-Dive:** Detailed single-event diagnostics and individual sensor telemetry are segregated into **Live Monitoring**, **Anomaly Events**, and **Component Analysis**.
        """))

# =============================================================================
# PAGE 2: LIVE MONITORING
# =============================================================================
elif selected_page == nav_live:
    render_condition_status_panel(selected_turbine, selected_event, ev_score, threshold_val, score_margin, primary_comp, is_abnormal)
    
    res_df = load_event_residuals(model_key, selected_event, selected_farm)
    if not res_df.empty:
        tgt_col = "target_name" if "target_name" in res_df.columns else "target_column"
        available_targets = sorted(res_df[tgt_col].unique())
        selected_target = st.selectbox("Select SCADA Telemetry Signal", options=available_targets, index=0)
        
        c1, c2 = st.columns(2)
        with c1:
            fig_act = plot_actual_vs_expected(res_df, selected_target)
            st.plotly_chart(fig_act, use_container_width=True)
        with c2:
            fig_z = plot_zscore_residuals(res_df, selected_target)
            st.plotly_chart(fig_z, use_container_width=True)
    else:
        st.info("Time-series telemetry residuals data unavailable for selected event.")

# =============================================================================
# PAGE 3: ANOMALY EVENTS (HISTORICAL EVENT INVESTIGATION MODULE)
# =============================================================================
elif selected_page == nav_anomaly:
    # -------------------------------------------------------------------------
    # 1. EVENT DOSSIER PREPARATION & DATA LINKAGE
    # -------------------------------------------------------------------------
    attr_df = load_attribution_matrix(model_key, selected_farm)
    
    # Merge event index, scores and attribution data into comprehensive investigation frame
    if not event_index_df.empty and not event_scores_df.empty:
        investigation_df = event_index_df.merge(
            event_scores_df[["independent_event_id", strategy_key, "persistence_score", "n_valid_observations"]],
            on="independent_event_id",
            how="left"
        )
        if not attr_df.empty:
            investigation_df = investigation_df.merge(
                attr_df[["independent_event_id", "primary_component", "primary_component_score"]],
                on="independent_event_id",
                how="left"
            )
        else:
            investigation_df["primary_component"] = "Transformer"
            investigation_df["primary_component_score"] = 0.0
            
        investigation_df["score"] = investigation_df[strategy_key]
        investigation_df["pred_condition"] = investigation_df["score"].apply(
            lambda s: "Anomaly" if s >= threshold_val else "Normal"
        )
        # Classification correctness: ground-truth vs model prediction
        investigation_df["is_correct"] = (
            investigation_df["pred_condition"].str.lower() == investigation_df["event_label"].str.lower()
        )
        investigation_df["result_status"] = investigation_df["is_correct"].map(
            lambda c: "Correct (Match)" if c else "Discrepancy"
        )
        investigation_df["clean_desc"] = investigation_df["event_description"].fillna("Normal Baseline Control Period")
    else:
        investigation_df = pd.DataFrame()

    # -------------------------------------------------------------------------
    # 2. ADVANCED EVENT INVESTIGATION FILTERS
    # -------------------------------------------------------------------------
    st.markdown("<div style='font-size:18px; font-weight:800; color:#0f172a;'>Historical Event Investigation & Forensic Audit</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:12px; color:#64748b; margin-top:-2px; margin-bottom:12px;'>Audit event physical records, ground-truth labels vs model predictions, and multi-sensor causal evidence.</div>", unsafe_allow_html=True)
    
    with st.container(border=True):
        st.markdown("<div style='font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:6px;'>EVENT REGISTER FILTERS</div>", unsafe_allow_html=True)
        col_f1, col_f2, col_f3, col_f4 = st.columns(4)
        
        all_turb_options = ["All Turbines"] + sorted(investigation_df["turbine_uid"].unique().tolist()) if not investigation_df.empty else ["All Turbines"]
        all_type_options = ["All Event Types", "Anomaly Events", "Normal Control Windows"]
        all_sub_options = ["All Subsystems"] + sorted(investigation_df["primary_component"].dropna().unique().tolist()) if not investigation_df.empty else ["All Subsystems"]
        all_res_options = ["All Results", "Correct (Match)", "Discrepancy"]
        
        with col_f1:
            sel_filter_turb = st.selectbox("Filter Turbine", all_turb_options, index=0)
        with col_f2:
            sel_filter_type = st.selectbox("Ground-Truth Type", all_type_options, index=0)
        with col_f3:
            sel_filter_sub = st.selectbox("Associated Subsystem", all_sub_options, index=0)
        with col_f4:
            sel_filter_res = st.selectbox("Classification Result", all_res_options, index=0)
            
    # Apply filtering to table view
    filtered_events_df = investigation_df.copy() if not investigation_df.empty else pd.DataFrame()
    if not filtered_events_df.empty:
        if sel_filter_turb != "All Turbines":
            filtered_events_df = filtered_events_df[filtered_events_df["turbine_uid"] == sel_filter_turb]
        if sel_filter_type == "Anomaly Events":
            filtered_events_df = filtered_events_df[filtered_events_df["event_label"] == "anomaly"]
        elif sel_filter_type == "Normal Control Windows":
            filtered_events_df = filtered_events_df[filtered_events_df["event_label"] == "normal"]
        if sel_filter_sub != "All Subsystems":
            filtered_events_df = filtered_events_df[filtered_events_df["primary_component"] == sel_filter_sub]
        if sel_filter_res != "All Results":
            filtered_events_df = filtered_events_df[filtered_events_df["result_status"] == sel_filter_res]

    # Active investigated event selector (defaults to selected_event from global bar if present)
    available_candidate_events = filtered_events_df["independent_event_id"].tolist() if not filtered_events_df.empty else investigation_df["independent_event_id"].tolist()
    default_inv_idx = 0
    if selected_event in available_candidate_events:
        default_inv_idx = available_candidate_events.index(selected_event)
        
    c_sel1, c_sel2 = st.columns([4, 6])
    with c_sel1:
        active_investigate_id = st.selectbox(
            "Select Target Event for Forensic Investigation",
            options=available_candidate_events,
            index=default_inv_idx,
            help="Choose any event window to inspect its timeline, residual deviations, and ground truth record."
        )
        
    # Retrieve row details for the active event
    active_row = investigation_df[investigation_df["independent_event_id"] == active_investigate_id].iloc[0] if not investigation_df.empty else None
    
    if active_row is not None:
        inv_turbine = active_row["turbine_uid"]
        inv_score = float(active_row["score"])
        inv_gt = str(active_row["event_label"])
        inv_pred = str(active_row["pred_condition"])
        inv_correct = bool(active_row["is_correct"])
        inv_desc = str(active_row["clean_desc"])
        inv_comp = str(active_row["primary_component"])
        inv_start = active_row.get("event_start", None)
        inv_end = active_row.get("event_end", None)
    else:
        inv_turbine = selected_turbine
        inv_score = ev_score
        inv_gt = ev_label
        inv_pred = "Anomaly" if is_abnormal else "Normal"
        inv_correct = (inv_gt.lower() == inv_pred.lower())
        inv_desc = "Turbine SCADA Evaluation Period"
        inv_comp = primary_comp
        inv_start = None
        inv_end = None

    # -------------------------------------------------------------------------
    # 3. DETECTION SUMMARY & EVENT DETAILS (SECTION 6 & 7)
    # -------------------------------------------------------------------------
    render_event_investigation_summary(
        event_id=active_investigate_id,
        turbine_uid=inv_turbine,
        score=inv_score,
        threshold=threshold_val,
        gt_label=inv_gt,
        pred_condition=inv_pred,
        is_correct=inv_correct,
        category_desc=inv_desc,
        primary_comp=inv_comp
    )
    
    # -------------------------------------------------------------------------
    # 4. EVENT TIMELINE & DETECTION EVIDENCE (SECTION 3 & 4)
    # -------------------------------------------------------------------------
    res_inv = load_event_residuals(model_key, active_investigate_id, selected_farm)
    
    c_time, c_evid = st.columns([6, 4])
    with c_time:
        fig_timeline = plot_event_timeline(res_inv, active_investigate_id, inv_start, inv_end, threshold_val)
        st.plotly_chart(fig_timeline, use_container_width=True)
        
    with c_evid:
        fig_evidence = plot_detection_evidence_chart(res_inv)
        st.plotly_chart(fig_evidence, use_container_width=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # -------------------------------------------------------------------------
    # 5. EVENT COMPARISON WITH NORMAL CONTROL BASELINE (SECTION 5)
    # -------------------------------------------------------------------------
    st.markdown("<div style='font-size:16px; font-weight:800; color:#0f172a;'>Comparative Analysis: Event vs Normal Control Baseline</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:12px; color:#64748b; margin-top:-2px; margin-bottom:12px;'>Evaluate how the investigated event compares to a verified healthy control window across identical telemetry signals.</div>", unsafe_allow_html=True)
    
    # Identify available normal control events for comparison
    normal_controls = investigation_df[investigation_df["event_label"] == "normal"]["independent_event_id"].tolist() if not investigation_df.empty else ["E71"]
    control_candidate = "E71" if "E71" in normal_controls and active_investigate_id != "E71" else (normal_controls[0] if normal_controls else "E71")
    
    c_ctrl1, c_ctrl2 = st.columns([4, 6])
    with c_ctrl1:
        sel_control_id = st.selectbox(
            "Reference Control Event Window",
            options=normal_controls,
            index=normal_controls.index(control_candidate) if control_candidate in normal_controls else 0
        )
        
    # Get available target signals for comparison
    available_targets_compare = ["dT_genbrg_nde", "dT_gbx_brg", "dT_hyd_oil", "dT_trafo", "power_curve_dev", "sensor_5_std"]
    if not res_inv.empty:
        tgt_col = "target_name" if "target_name" in res_inv.columns else "target_column"
        available_targets_compare = sorted(res_inv[tgt_col].unique().tolist())
        
    with c_ctrl2:
        sel_compare_signal = st.selectbox("Telemetry Signal to Compare", options=available_targets_compare, index=0)
        
    res_ctrl = load_event_residuals(model_key, sel_control_id, selected_farm)
    fig_comp_overlay = plot_event_comparison_scada(res_inv, res_ctrl, target_signal=sel_compare_signal, inv_id=active_investigate_id, ctrl_id=sel_control_id)
    st.plotly_chart(fig_comp_overlay, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # -------------------------------------------------------------------------
    # 6. EVENT REGISTER (SECTION 1 & 2)
    # -------------------------------------------------------------------------
    st.markdown("<div style='font-size:16px; font-weight:800; color:#0f172a;'>Comprehensive Event Register & Ground-Truth Audit Log</div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:12px; color:#64748b; margin-top:-4px;'>Audit table of all evaluated events. Highlights ground-truth fault status against NBM model decisions without equating statistical variance to physical damage.</p>", unsafe_allow_html=True)
    
    if not filtered_events_df.empty:
        display_reg_df = filtered_events_df[[
            "independent_event_id", "turbine_uid", "event_start", "event_end",
            "event_label", "score", "pred_condition", "result_status",
            "primary_component", "clean_desc"
        ]].copy()
        
        display_reg_df["score"] = display_reg_df["score"].map(lambda s: f"{s:.4f}")
        display_reg_df = display_reg_df.rename(columns={
            "independent_event_id": "Event ID",
            "turbine_uid": "Turbine ID",
            "event_start": "Start Time",
            "event_end": "End Time",
            "event_label": "Ground-Truth Label",
            "score": "P95 Anomaly Score",
            "pred_condition": "Model Condition",
            "result_status": "Classification Outcome",
            "primary_component": "Leading Subsystem",
            "clean_desc": "Historical Category / Log"
        })
        
        st.dataframe(
            display_reg_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No events match the selected filter criteria.")

# =============================================================================
# PAGE 4: COMPONENT ANALYSIS
# =============================================================================
elif selected_page == nav_comp:
    st.markdown(f"### Physical Subsystem Attribution: Turbine **{selected_turbine}** ({selected_event})")
    
    comp_scores_all = load_component_scores(model_key, selected_farm)
    ev_comp = comp_scores_all[comp_scores_all["independent_event_id"] == selected_event] if not comp_scores_all.empty else pd.DataFrame()
    
    if not ev_comp.empty:
        score_col = "component_p95" if strategy_key == "event_p95_score" else "component_score"
        tot_sum = ev_comp[score_col].sum() if ev_comp[score_col].sum() > 0 else 1.0
        
        comp_display_df = pd.DataFrame({
            "component_group": ev_comp["component_group"],
            "contribution_score": ev_comp[score_col],
            "pct": (ev_comp[score_col] / tot_sum * 100.0)
        })
        
        c1, c2 = st.columns([7, 3])
        with c1:
            fig_comp = plot_component_attribution_percentage(comp_display_df, primary_comp)
            st.plotly_chart(fig_comp, use_container_width=True)
        with c2:
            st.markdown(textwrap.dedent(f"""\
            <div style="background-color:#ffffff; border:1px solid #e5e7eb; border-left:4px solid #0284c7; padding:18px; border-radius:0px; box-shadow:0 1px 3px rgba(0,0,0,0.04);">
                <div style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">PRIMARY CONTRIBUTOR</div>
                <div style="font-size:20px; font-weight:800; color:#0f172a; margin:4px 0 8px 0;">{primary_comp.replace('_', ' ')}</div>
                <div style="font-size:13px; color:#334155;">Relative Share: <b style="color:#0284c7;">{(ev_comp[ev_comp['component_group']==primary_comp][score_col].values[0]/tot_sum*100.0 if not ev_comp[ev_comp['component_group']==primary_comp].empty else 0.0):.1f}%</b></div>
            </div>
            """), unsafe_allow_html=True)
            
    feat_rank_df = load_feature_ranking(model_key, selected_farm)
    render_feature_contribution_table(feat_rank_df)

# =============================================================================
# PAGE 5: MODEL PERFORMANCE (MODEL BENCHMARK)
# =============================================================================
elif selected_page == nav_model:
    st.markdown("### Official 12-Combination LOEO Cross-Validation Benchmark")
    st.markdown("<p style='font-size:13px; color:#64748b; margin-top:-6px;'>Out-of-fold performance evaluated across 21 independent leave-one-event-out validation folds.</p>", unsafe_allow_html=True)
    
    comp_df = load_model_comparison(selected_farm)
    if not comp_df.empty:
        df_bench = comp_df.copy()
        df_bench["det_rate"] = (df_bench["recall"] * 100.0).round(1)
        df_bench["far_rate"] = (df_bench["fpr"] * 100.0).round(1)
        df_bench["specificity"] = ((1.0 - df_bench["fpr"]) * 100.0).round(1)
        
        st.dataframe(
            df_bench[["model", "strategy", "det_rate", "far_rate", "specificity", "roc_auc", "pr_auc", "f1_max", "optimal_threshold"]].rename(columns={
                "model": "Model Family",
                "strategy": "Aggregation Strategy",
                "det_rate": "Detection Rate (Recall %)",
                "far_rate": "False Alarm Rate (FPR %)",
                "specificity": "Specificity (%)",
                "roc_auc": "ROC-AUC",
                "pr_auc": "PR-AUC",
                "f1_max": "Max F1 Score",
                "optimal_threshold": "Calibrated Threshold"
            }),
            use_container_width=True,
            height=400
        )
        
    st.markdown("<br>", unsafe_allow_html=True)
    fig_agg = plot_aggregation_comparison(comp_df)
    st.plotly_chart(fig_agg, use_container_width=True)

# =============================================================================
# PAGE 6: EVENT HISTORY
# =============================================================================
elif selected_page == nav_history:
    st.markdown("### Historical LOEO Event Log (21 Evaluated Events)")
    
    scores_df = load_event_scores(model_key, selected_farm)
    if not scores_df.empty and not event_index_df.empty:
        merged_events = event_index_df.merge(scores_df[["independent_event_id", strategy_key]], on="independent_event_id", how="left")
        merged_events["score"] = merged_events[strategy_key]
        merged_events["margin"] = merged_events["score"] - threshold_val
        merged_events["decision"] = merged_events["score"].map(lambda s: "Abnormal" if s >= threshold_val else "Normal")
        
        f1, f2 = st.columns(2)
        with f1:
            filter_t = st.selectbox("Filter by Turbine Asset", ["All"] + sorted(merged_events["turbine_uid"].unique().tolist()))
        with f2:
            filter_l = st.selectbox("Filter Ground-Truth Label", ["All", "anomaly", "normal"])
            
        df_show = merged_events.copy()
        if filter_t != "All": df_show = df_show[df_show["turbine_uid"] == filter_t]
        if filter_l != "All": df_show = df_show[df_show["event_label"] == filter_l]
        
        st.dataframe(
            df_show[["independent_event_id", "turbine_uid", "event_start", "event_end", "event_label", "event_description", "score", "margin", "decision"]].rename(columns={
                "independent_event_id": "Event ID",
                "turbine_uid": "Turbine Asset",
                "event_start": "Start Time",
                "event_end": "End Time",
                "event_label": "Ground Truth",
                "event_description": "Historical Description",
                "score": "Anomaly Score",
                "margin": "Score Margin",
                "decision": "System Decision"
            }),
            use_container_width=True,
            height=450
        )

# =============================================================================
# PAGE 7: HOW IT WORKS
# =============================================================================
elif selected_page == nav_how:
    st.markdown("### End-to-End Methodological Architecture")
    
    st.markdown(textwrap.dedent("""\
    <div style="background-color:#ffffff; border:1px solid #e5e7eb; border-radius:0px; padding:20px; box-shadow:0 1px 3px rgba(0,0,0,0.04); margin-bottom:16px;">
        <div style="display:flex; justify-content:space-between; gap:10px; text-align:center;">
            <div style="flex:1; background-color:#f8fafc; border:1px solid #e2e8f0; padding:10px; border-radius:0px;">
                <div style="font-size:11px; font-weight:700; color:#0284c7;">STEP 1</div>
                <div style="font-size:12px; font-weight:700; color:#0f172a; margin-top:2px;">SCADA TELEMETRY</div>
            </div>
            <div style="align-self:center; color:#94a3b8; font-weight:800;">→</div>
            <div style="flex:1; background-color:#f8fafc; border:1px solid #e2e8f0; padding:10px; border-radius:0px;">
                <div style="font-size:11px; font-weight:700; color:#0284c7;">STEP 2</div>
                <div style="font-size:12px; font-weight:700; color:#0f172a; margin-top:2px;">NBM MODEL</div>
            </div>
            <div style="align-self:center; color:#94a3b8; font-weight:800;">→</div>
            <div style="flex:1; background-color:#f8fafc; border:1px solid #e2e8f0; padding:10px; border-radius:0px;">
                <div style="font-size:11px; font-weight:700; color:#0284c7;">STEP 3</div>
                <div style="font-size:12px; font-weight:700; color:#0f172a; margin-top:2px;">Z-SCORE RESIDUALS</div>
            </div>
            <div style="align-self:center; color:#94a3b8; font-weight:800;">→</div>
            <div style="flex:1; background-color:#f8fafc; border:1px solid #e2e8f0; padding:10px; border-radius:0px;">
                <div style="font-size:11px; font-weight:700; color:#0284c7;">STEP 4</div>
                <div style="font-size:12px; font-weight:700; color:#0f172a; margin-top:2px;">P95 AGGREGATION</div>
            </div>
            <div style="align-self:center; color:#94a3b8; font-weight:800;">→</div>
            <div style="flex:1; background-color:#f8fafc; border:1px solid #e2e8f0; padding:10px; border-radius:0px;">
                <div style="font-size:11px; font-weight:700; color:#dc2626;">STEP 5</div>
                <div style="font-size:12px; font-weight:700; color:#0f172a; margin-top:2px;">ATTRIBUTION & SOP</div>
            </div>
        </div>
    </div>
    """), unsafe_allow_html=True)

# =============================================================================
# PAGE 8: MAINTENANCE GUIDE
# =============================================================================
elif selected_page == nav_maint:
    st.markdown("### Field Maintenance & Inspection Guide")
    render_condition_status_panel(selected_turbine, selected_event, ev_score, threshold_val, score_margin, primary_comp, is_abnormal)
    
    feat_rank_df = load_feature_ranking(model_key, selected_farm)
    top_feat_name = feat_rank_df.iloc[0]["target_column"] if not feat_rank_df.empty else "dT_genbrg_nde"
    render_maintenance_recommendation(primary_comp, top_feat_name)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Subsystem SCADA Telemetry & Residual Deviations")
    render_feature_contribution_table(feat_rank_df)

# =============================================================================
# PAGE 9: SYSTEM CONFIGURATION
# =============================================================================
elif selected_page == nav_system:
    st.markdown("### Data Manifest & Pipeline Configuration")
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(textwrap.dedent("""\
        <div class="kpi-card-unified">
            <div class="kpi-card-label">DATASET</div>
            <div class="kpi-card-value">Wind Farm A</div>
            <div class="kpi-card-sub">425,023 SCADA Rows</div>
        </div>
        """), unsafe_allow_html=True)
    with c2:
        st.markdown(textwrap.dedent("""\
        <div class="kpi-card-unified">
            <div class="kpi-card-label">LOEO FOLDS</div>
            <div class="kpi-card-value">21 Folds</div>
            <div class="kpi-card-sub">11 Anomaly / 10 Control Folds</div>
        </div>
        """), unsafe_allow_html=True)
    with c3:
        st.markdown(textwrap.dedent("""\
        <div class="kpi-card-unified">
            <div class="kpi-card-label">CONDITIONING</div>
            <div class="kpi-card-value">8 Features</div>
            <div class="kpi-card-sub">Wind, Power, Bins</div>
        </div>
        """), unsafe_allow_html=True)
    with c4:
        st.markdown(textwrap.dedent("""\
        <div class="kpi-card-unified">
            <div class="kpi-card-label">TARGET SIGNALS</div>
            <div class="kpi-card-value">21 Signals</div>
            <div class="kpi-card-sub">7 Component Groups</div>
        </div>
        """), unsafe_allow_html=True)

