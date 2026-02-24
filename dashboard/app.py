import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go

from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="A/B Test Business Impact",
    layout="wide"
)

# --------------------------------------------------
# Global Theme Styling (Premium Dark + Elevated)
# --------------------------------------------------
st.markdown("""
<style>
body {
    background-color: #0B0F17;
    color: #E5E7EB;
}

/* Section Titles */
.section-title {
    font-size: 22px;
    font-weight: 600;
    margin-top: 10px;
    margin-bottom: 14px;
}

/* KPI Cards */
.metric-card {
    background: linear-gradient(145deg, #121826, #0F1625);
    padding: 22px 24px;
    border-radius: 16px;
    border: 1px solid #1F2937;
    box-shadow: 0px 8px 24px rgba(0,0,0,0.35);
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.metric-label {
    font-size: 13px;
    color: #9CA3AF;
    margin-bottom: 6px;
}

.metric-value {
    font-size: 30px;
    font-weight: 600;
    color: #E5E7EB;
}

/* Simulator Panel */
.simulator-panel {
    background: linear-gradient(145deg, #121826, #0E1523);
    padding: 26px;
    border-radius: 18px;
    border: 1px solid #1F2937;
    box-shadow: 0px 10px 28px rgba(0,0,0,0.4);
}

/* Subtle Cards */
.subtle-card {
    background-color: #121826;
    padding: 16px 18px;
    border-radius: 14px;
    border: 1px solid #1F2937;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Fixed Experiment Results
# --------------------------------------------------
cr_ad = 0.025547
cr_psa = 0.017854
abs_lift = cr_ad - cr_psa

lift_low = 0.025135 - 0.019546
lift_high = 0.025958 - 0.016162

# --------------------------------------------------
# Sidebar Inputs
# --------------------------------------------------
st.sidebar.header("Business Assumptions")

# traffic = st.sidebar.slider("Monthly Users Exposed", 100000, 2000000, 588101, step=50000)
# aov = st.sidebar.slider("Average Order Value (₹)", 100, 5000, 1000, step=100)
# ad_spend = st.sidebar.slider("Monthly Ad Spend (₹)", 100000, 5000000, 1500000, step=100000)

traffic = st.sidebar.number_input(
    "Monthly Users Exposed",
    min_value=1000,
    max_value=2000000,
    value=588101,
    step=50000
)

st.sidebar.caption(f"Selected: {traffic:,}")

aov = st.sidebar.number_input(
    "Average Order Value (₹)",
    min_value=10,
    max_value=5000,
    value=1000,
    step=100
)

st.sidebar.caption(f"Selected: ₹{aov:,}")

ad_spend = st.sidebar.number_input(
    "Monthly Ad Spend (₹)",
    min_value=100000,
    max_value=5000000,
    value=1500000,
    step=100000
)

st.sidebar.caption(f"Selected: ₹{ad_spend:,}")

# --------------------------------------------------
# Core Calculations
# --------------------------------------------------
incremental_conversions = abs_lift * traffic
rev_expected = incremental_conversions * aov
conv_low = lift_low * traffic
conv_high = lift_high * traffic
rev_low = conv_low * aov
rev_high = conv_high * aov
roi = (rev_expected - ad_spend) / ad_spend
net_profit = rev_expected - ad_spend

# --------------------------------------------------
# Header
# --------------------------------------------------
st.markdown("## A/B Test Business Impact Overview")

# --------------------------------------------------
# KPI Tiles
# --------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Absolute Conversion Lift</div>
        <div class="metric-value">{abs_lift*100:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Incremental Conversions</div>
        <div class="metric-value">{int(incremental_conversions):,}</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Expected Incremental Revenue</div>
        <div class="metric-value">₹{int(rev_expected):,}</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    roi_color = "#22C55E" if roi > 0 else "#EF4444"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Return on Investment</div>
        <div class="metric-value" style="color:{roi_color}">{roi:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# --------------------------------------------------
# Projected Financial Impact Panel
# --------------------------------------------------
st.markdown('<div class="section-title">Projected Financial Impact</div>', unsafe_allow_html=True)

left, right = st.columns([1, 1.4])

with left:
    st.markdown(f"""
    <div class="simulator-panel">
        <div class="metric-label">Monthly Users</div>
        <div class="metric-value">{traffic:,}</div>
        <br>
        <div class="metric-label">Average Revenue per Order</div>
        <div class="metric-value">₹{aov:,}</div>
        <br>
        <div class="metric-label">Ad Spend</div>
        <div class="metric-value">₹{ad_spend:,}</div>
        <br>
        <div class="metric-label">Net Profit</div>
        <div class="metric-value" style="color:{'#22C55E' if net_profit>0 else '#EF4444'}">₹{int(net_profit):,}</div>
    </div>
    """, unsafe_allow_html=True)

with right:

    scenarios = ["Conservative", "Expected", "Optimistic"]
    revenues = [rev_low, rev_expected, rev_high]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=scenarios,
            y=[r / 1_000_000 for r in revenues],
            # marker=dict(
            #     color=["#6B7280", "#4F7DF3", "#10B981"]  # subdued → primary → positive
            # ),
            marker = dict(color=['#E07A5F', '#E07A5F', '#E07A5F']),
            hovertemplate="<b>Scenario:</b> %{x}<br><b>Revenue:</b> ₹%{y:.2f}M<extra></extra>",
        )
    )

    fig.update_layout(
        height=420,
        margin=dict(l=40, r=20, t=10, b=40),
        plot_bgcolor="#121826",
        paper_bgcolor="#0B0F17",
        font=dict(color="#E5E7EB", size=12),
        xaxis=dict(
            title="Scenario",
            showgrid=False,
            linecolor="#374151",
            tickfont=dict(color="#9CA3AF"),
        ),
        yaxis=dict(
            title="Revenue (₹ Millions)",
            showgrid=True,
            gridcolor="rgba(55,65,81,0.3)",
            tickfont=dict(color="#9CA3AF"),
        ),
        hoverlabel=dict(
            bgcolor="#111827",
            bordercolor="#374151",
            font=dict(color="#E5E7EB")
        )
    )

    st.plotly_chart(fig, width='stretch')
    # plt.style.use("dark_background")
    # fig, ax = plt.subplots(figsize=(8, 5.5), facecolor="#121826")
    # ax.set_facecolor("#121826")

    # scenarios = ["Conservative", "Expected", "Optimistic"]
    # revenues = [rev_low, rev_expected, rev_high]

    # ax.bar(scenarios, revenues, color="#E07A5F")
    # ax.set_ylabel("Revenue (₹)")
    # # ax.tick_params(colors="#FDFDFF")
    # ax.spines[:].set_color("#374151")
    # ax.grid(axis='y', linestyle='--', alpha=0.3)

    # st.pyplot(fig)


# Add Horizontal line
st.markdown("<hr style='border:1px solid #374151'>", unsafe_allow_html=True)

# st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)


# --------------------------------------------------
# Tabs for Deep Analysis
# --------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "Statistical Validity",
    "Segment Uplift",
    "Bayesian Evidence"
])

# ---------------- Statistical Validity ----------------
with tab1:
    colA, colB, colC = st.columns(3)

    baseline_cr = colA.slider("Baseline Conversion Rate", 0.001, 0.20, cr_psa, step=0.001)
    mde = colB.slider("Minimum Detectable Effect", 0.001, 0.05, 0.005, step=0.001)
    power = colC.slider("Statistical Power", 0.70, 0.99, 0.80, step=0.01)

    effect_size = proportion_effectsize(baseline_cr, baseline_cr + mde)
    analysis = NormalIndPower()
    required_n = int(np.ceil(analysis.solve_power(effect_size=effect_size, power=power, alpha=0.05)))

    total_required = required_n * 2
    estimated_days = total_required / traffic * 30

    k1, k2, k3 = st.columns(3)
    k1.metric("Users per Variant", f"{required_n:,}")
    k2.metric("Total Sample Size", f"{total_required:,}")
    k3.metric("Estimated Duration (days)", f"{estimated_days:.1f}")

# ---------------- Segment Uplift ----------------
with tab2:
    df = pd.read_csv("../data/marketing_AB_processed.csv")
    df['converted'] = df['converted'].astype(bool)

    chosen_option = st.selectbox("Segmentation Dimension", ["Week day", "Hour of the Day", "Daypart"])

    segment_option = {
        "Week day": "most ads day",
        "Hour of the Day": "most ads hour",
        "Daypart": "daypart"
    }[chosen_option]

    segment_summary = (
        df.groupby([segment_option, "test group"])["converted"]
        .mean().reset_index()
        .pivot(index=segment_option, columns="test group", values="converted")
    )
    segment_summary["uplift"] = segment_summary["ad"] - segment_summary["psa"]

    # Ensure correct sorting logic
    segment_summary = segment_summary.sort_values("uplift", ascending=False)

    # Create figure
    fig2 = go.Figure()

    if chosen_option == "Hour of the Day":
        segment_summary = segment_summary.sort_index()

        fig2.add_trace(
            go.Scatter(
                x=segment_summary.index.astype(str),
                y=segment_summary["uplift"],
                mode="lines+markers",
                line=dict(color="#10B981", width=3),
                marker=dict(size=6),
                hovertemplate="<b>Hour:</b> %{x}<br><b>Lift:</b> %{y:.3f}<extra></extra>",
            )
        )

        x_title = "Time (24 hr)"

    else:
        fig2.add_trace(
            go.Bar(
                x=segment_summary.index.astype(str),
                y=segment_summary["uplift"],
                marker=dict(color="#E07A5F"),
                hovertemplate="<b>Segment:</b> %{x}<br><b>Lift:</b> %{y:.3f}<extra></extra>",
            )
        )

        x_title = "Segment"

    # Layout styling aligned to premium dark theme
    fig2.update_layout(
        height=420,
        margin=dict(l=40, r=20, t=10, b=40),
        plot_bgcolor="#121826",
        paper_bgcolor="#0B0F17",
        font=dict(color="#E5E7EB", size=12),
        xaxis=dict(
            title=x_title,
            showgrid=False,
            linecolor="#374151",
            tickfont=dict(color="#9CA3AF"),
        ),
        yaxis=dict(
            title="Absolute Conversion Lift",
            showgrid=True,
            gridcolor="rgba(55,65,81,0.3)",
            tickfont=dict(color="#9CA3AF"),
        ),
        hoverlabel=dict(
            bgcolor="#111827",
            bordercolor="#374151",
            font=dict(color="#E5E7EB")
        )
    )

    st.plotly_chart(fig2, width='stretch')


    # plt.style.use("dark_background")
    # fig2, ax2 = plt.subplots(figsize=(8,4), facecolor="#0B0F17")
    # ax2.set_facecolor("#121826")

    # segment_summary = segment_summary.sort_values("uplift", ascending=False)

    # if chosen_option == "Hour of the Day":
    #     segment_summary = segment_summary.sort_index()
    #     ax2.plot(segment_summary.index.astype(str), segment_summary["uplift"], color="#10B981")
    #     ax2.set_xlabel("Time (24 hr)")

    # else:
    #     ax2.bar(segment_summary.index.astype(str), segment_summary["uplift"], color="#E07A5F")
    # # ax2.tick_params(colors="#9CA3AF")
    # ax2.set_ylabel("Absolute Conversion Lift")
    # ax2.spines[:].set_color("#374151")
    # ax2.grid(axis='y', linestyle='--', alpha=0.3)

    # st.pyplot(fig2)

# ---------------- Bayesian Evidence ----------------
with tab3:
    conversion_rates = df.groupby("test group")["converted"].agg(["count", "sum"])

    conv_test = int(conversion_rates.loc["ad", "sum"])
    n_test = int(conversion_rates.loc["ad", "count"])
    conv_ctrl = int(conversion_rates.loc["psa", "sum"])
    n_ctrl = int(conversion_rates.loc["psa", "count"])

    test_samples = np.random.beta(conv_test+1, n_test-conv_test+1, 100000)
    ctrl_samples = np.random.beta(conv_ctrl+1, n_ctrl-conv_ctrl+1, 100000)
    uplift_samples = test_samples - ctrl_samples

    prob = (uplift_samples > 0).mean()
    ci = np.percentile(uplift_samples, [2.5, 97.5])
    mean_uplift = uplift_samples.mean()

    b1, b2, b3 = st.columns(3)
    b1.metric("P(Treatment > Control)", f"{prob:.3f}")
    b2.metric("Mean Uplift", f"{mean_uplift*100:.2f}%")
    b3.metric("95% Credible Interval", f"[{ci[0]*100:.2f}%, {ci[1]*100:.2f}%]")

    plt.style.use("dark_background")
    fig3, ax3 = plt.subplots(figsize=(8,4), facecolor="#0B0F17")
    ax3.set_facecolor("#121826")
    ax3.hist(uplift_samples, bins=100, density=True, color="#4F7DF3")
    ax3.axvline(0, linestyle="--", color="#9CA3AF")
    # ax3.tick_params(colors="#9CA3AF")
    ax3.spines[:].set_color("#374151")

    st.pyplot(fig3)


################################################################################################################################
################################################################################################################################
################################################################################################################################


# import streamlit as st
# import numpy as np
# import pandas as pd
# import matplotlib.pyplot as plt

# from statsmodels.stats.power import NormalIndPower
# from statsmodels.stats.proportion import proportion_effectsize

# # --------------------------------------------------
# # Page Config
# # --------------------------------------------------
# st.set_page_config(
#     page_title="A/B Test Business Impact",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# # --------------------------------------------------
# # Dark Premium Theme Styling
# # --------------------------------------------------
# st.markdown("""
# <style>
# body {
#     background-color: #0B0F17;
#     color: #E5E7EB;
# }
# .metric-card {
#     background-color: #121826;
#     padding: 18px 20px;
#     border-radius: 14px;
#     border: 1px solid #1F2937;
# }
# .metric-label {
#     font-size: 13px;
#     color: #9CA3AF;
#     margin-bottom: 6px;
# }
# .metric-value {
#     font-size: 28px;
#     font-weight: 600;
#     color: #E5E7EB;
# }
# .subtle-card {
#     background-color: #121826;
#     padding: 14px 16px;
#     border-radius: 12px;
#     border: 1px solid #1F2937;
# }
# .section-title {
#     font-size: 20px;
#     font-weight: 600;
#     margin-top: 10px;
#     margin-bottom: 12px;
# }
# </style>
# """, unsafe_allow_html=True)

# # --------------------------------------------------
# # Fixed Experiment Results
# # --------------------------------------------------
# cr_ad = 0.025547
# cr_psa = 0.017854
# abs_lift = cr_ad - cr_psa

# lift_low = 0.025135 - 0.019546
# lift_high = 0.025958 - 0.016162

# # --------------------------------------------------
# # Sidebar Controls
# # --------------------------------------------------
# st.sidebar.header("Business Assumptions")

# traffic = st.sidebar.slider(
#     "Monthly Users Exposed",
#     min_value=100_000,
#     max_value=2_000_000,
#     value=588_101,
#     step=50_000
# )

# aov = st.sidebar.slider(
#     "Average Order Value (₹)",
#     min_value=100,
#     max_value=5000,
#     value=1000,
#     step=100
# )

# ad_spend = st.sidebar.slider(
#     "Monthly Ad Spend (₹)",
#     min_value=100_000,
#     max_value=5_000_000,
#     value=1_500_000,
#     step=100_000
# )

# # --------------------------------------------------
# # Core Calculations
# # --------------------------------------------------
# incremental_conversions = abs_lift * traffic
# rev_expected = incremental_conversions * aov

# conv_low = lift_low * traffic
# conv_high = lift_high * traffic

# rev_low = conv_low * aov
# rev_high = conv_high * aov

# roi = (rev_expected - ad_spend) / ad_spend
# net_profit = rev_expected - ad_spend

# # --------------------------------------------------
# # Header
# # --------------------------------------------------
# st.markdown("## A/B Test Business Impact Overview")

# # --------------------------------------------------
# # Executive Summary KPI Row
# # --------------------------------------------------
# col1, col2, col3, col4 = st.columns(4)

# with col1:
#     st.markdown(f"""
#     <div class="metric-card">
#         <div class="metric-label">Absolute Conversion Lift</div>
#         <div class="metric-value">{abs_lift*100:.2f}%</div>
#     </div>
#     """, unsafe_allow_html=True)

# with col2:
#     st.markdown(f"""
#     <div class="metric-card">
#         <div class="metric-label">Incremental Conversions</div>
#         <div class="metric-value">{int(incremental_conversions):,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# with col3:
#     st.markdown(f"""
#     <div class="metric-card">
#         <div class="metric-label">Expected Incremental Revenue</div>
#         <div class="metric-value">₹{int(rev_expected):,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# with col4:
#     roi_color = "#16A34A" if roi > 0 else "#DC2626"
#     st.markdown(f"""
#     <div class="metric-card">
#         <div class="metric-label">Return on Investment</div>
#         <div class="metric-value" style="color:{roi_color}">{roi:.2f}</div>
#     </div>
#     """, unsafe_allow_html=True)

# # --------------------------------------------------
# # Secondary Summary Row (Risk Bounds & Net Impact)
# # --------------------------------------------------
# s1, s2, s3 = st.columns(3)

# with s1:
#     st.markdown(f"""
#     <div class="subtle-card">
#         <div class="metric-label">Conservative Revenue Estimate</div>
#         <div class="metric-value">₹{int(rev_low):,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# with s2:
#     st.markdown(f"""
#     <div class="subtle-card">
#         <div class="metric-label">Optimistic Revenue Estimate</div>
#         <div class="metric-value">₹{int(rev_high):,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# with s3:
#     profit_color = "#16A34A" if net_profit > 0 else "#DC2626"
#     st.markdown(f"""
#     <div class="subtle-card">
#         <div class="metric-label">Net Profit</div>
#         <div class="metric-value" style="color:{profit_color}">₹{int(net_profit):,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# # --------------------------------------------------
# # Financial Impact Simulator
# # --------------------------------------------------
# st.markdown('<div class="section-title">Financial Impact Simulator</div>', unsafe_allow_html=True)

# left, right = st.columns([1, 1.5])

# with left:
#     st.markdown(f"""
#     <div class="subtle-card">
#         <div class="metric-label">Monthly Users</div>
#         <div class="metric-value">{traffic:,}</div>
#     </div>
#     """, unsafe_allow_html=True)

#     st.markdown(f"""
#     <div class="subtle-card" style="margin-top:12px;">
#         <div class="metric-label">Average Order Value</div>
#         <div class="metric-value">₹{aov:,}</div>
#     </div>
#     """, unsafe_allow_html=True)

#     st.markdown(f"""
#     <div class="subtle-card" style="margin-top:12px;">
#         <div class="metric-label">Ad Spend</div>
#         <div class="metric-value">₹{ad_spend:,}</div>
#     </div>
#     """, unsafe_allow_html=True)

# with right:
#     scenario_df = pd.DataFrame({
#         "Scenario": ["Conservative", "Expected", "Optimistic"],
#         "Revenue": [rev_low, rev_expected, rev_high]
#     })

#     fig, ax = plt.subplots(figsize=(8, 4))
#     ax.bar(scenario_df["Scenario"], scenario_df["Revenue"])
#     ax.set_ylabel("Revenue (₹)")
#     ax.set_title("Projected Incremental Revenue")
#     st.pyplot(fig)

# # --------------------------------------------------
# # Deep-Dive Tabs
# # --------------------------------------------------
# tab1, tab2, tab3 = st.tabs([
#     "Statistical Validity",
#     "Segment Uplift",
#     "Bayesian Evidence"
# ])

# # ==================================================
# # TAB 1: Statistical Validity
# # ==================================================
# with tab1:
#     st.markdown("### Power & MDE Planning")

#     colA, colB, colC = st.columns(3)

#     with colA:
#         baseline_cr = st.slider(
#             "Baseline Conversion Rate",
#             0.001, 0.20, cr_psa, step=0.001, format="%.3f"
#         )

#     with colB:
#         mde = st.slider(
#             "Minimum Detectable Effect",
#             0.001, 0.05, 0.005, step=0.001, format="%.3f"
#         )

#     with colC:
#         power = st.slider(
#             "Statistical Power",
#             0.70, 0.99, 0.80, step=0.01
#         )

#     alpha = 0.05
#     effect_size = proportion_effectsize(baseline_cr, baseline_cr + mde)

#     analysis = NormalIndPower()
#     required_n = analysis.solve_power(
#         effect_size=effect_size,
#         power=power,
#         alpha=alpha,
#         ratio=1.0,
#         alternative='two-sided'
#     )

#     required_n = int(np.ceil(required_n))
#     total_required = required_n * 2
#     estimated_days = total_required / traffic * 30

#     k1, k2, k3 = st.columns(3)
#     k1.metric("Users per Variant", f"{required_n:,}")
#     k2.metric("Total Sample Size", f"{total_required:,}")
#     k3.metric("Estimated Duration (days)", f"{estimated_days:.1f}")

# # ==================================================
# # TAB 2: Segment Uplift
# # ==================================================
# with tab2:
#     df = pd.read_csv("../data/marketing_AB_processed.csv")
#     df['converted'] = df['converted'].astype(bool)

#     segment_option = st.selectbox(
#         "Segmentation Dimension",
#         ["most ads day", "most ads hour", "daypart"]
#     )

#     segment_summary = (
#         df.groupby([segment_option, "test group"])["converted"]
#         .mean()
#         .reset_index()
#         .pivot(index=segment_option, columns="test group", values="converted")
#     )

#     segment_summary["uplift"] = segment_summary["ad"] - segment_summary["psa"]
#     segment_summary = segment_summary.sort_values("uplift", ascending=False)

#     fig, ax = plt.subplots(figsize=(8, 4))
#     if segment_option == "most ads hour":
#         segment_summary = segment_summary.sort_index()
#         ax.plot(segment_summary.index.astype(str), segment_summary["uplift"], marker="o")
#         ax.set_xlabel("Hour")
#     else:
#         ax.bar(segment_summary.index.astype(str), segment_summary["uplift"])
#         ax.set_xlabel(segment_option)

#     ax.set_ylabel("Absolute Conversion Lift")
#     ax.set_title("Uplift by Segment")
#     st.pyplot(fig)

# # ==================================================
# # TAB 3: Bayesian Evidence
# # ==================================================
# with tab3:
#     conversion_rates = df.groupby("test group")["converted"].agg(["count", "sum"])

#     conv_test = int(conversion_rates.loc["ad", "sum"])
#     n_test = int(conversion_rates.loc["ad", "count"])
#     conv_ctrl = int(conversion_rates.loc["psa", "sum"])
#     n_ctrl = int(conversion_rates.loc["psa", "count"])

#     alpha_test = conv_test + 1
#     beta_test = n_test - conv_test + 1
#     alpha_ctrl = conv_ctrl + 1
#     beta_ctrl = n_ctrl - conv_ctrl + 1

#     simulations = 100_000
#     test_samples = np.random.beta(alpha_test, beta_test, simulations)
#     ctrl_samples = np.random.beta(alpha_ctrl, beta_ctrl, simulations)

#     uplift_samples = test_samples - ctrl_samples
#     prob_test_beats_control = (uplift_samples > 0).mean()
#     credible_interval = np.percentile(uplift_samples, [2.5, 97.5])
#     mean_uplift = uplift_samples.mean()

#     b1, b2, b3 = st.columns(3)
#     b1.metric("P(Treatment > Control)", f"{prob_test_beats_control:.3f}")
#     b2.metric("Mean Uplift", f"{mean_uplift*100:.2f}%")
#     b3.metric("95% Credible Interval", f"[{credible_interval[0]*100:.2f}%, {credible_interval[1]*100:.2f}%]")

#     fig = plt.figure(figsize=(8, 4))
#     plt.hist(uplift_samples, bins=100, density=True)
#     plt.axvline(0, linestyle="--")
#     plt.title("Posterior Distribution of Uplift")
#     plt.xlabel("Uplift")
#     plt.ylabel("Density")
#     st.pyplot(fig)





################################################################################################################################
################################################################################################################################
################################################################################################################################
################################################################################################################################

# import streamlit as st
# import numpy as np
# import matplotlib.pyplot as plt
# import pandas as pd

# from statsmodels.stats.power import NormalIndPower
# from statsmodels.stats.proportion import proportion_effectsize

# # ---------------------------
# # Page Configuration
# # ---------------------------
# st.set_page_config(
#     page_title="A/B Test Revenue Impact Dashboard",
#     layout="wide"
# )

# # ---------------------------
# # Title
# # ---------------------------
# st.title("📊 A/B Testing Business Impact Dashboard")
# st.markdown(
# """
# This dashboard translates A/B test lift into **incremental conversions, revenue impact, and ROI**.
# Adjust business assumptions to simulate real-world rollout scenarios.
# """
# )

# # ---------------------------
# # Fixed Experiment Results
# # ---------------------------
# cr_ad = 0.025547
# cr_psa = 0.017854
# abs_lift = cr_ad - cr_psa

# # CI bounds from notebook
# lift_low = 0.025135 - 0.019546
# lift_high = 0.025958 - 0.016162

# # ---------------------------
# # Sidebar Inputs
# # ---------------------------
# st.sidebar.header("Business Assumptions")

# traffic = st.sidebar.slider(
#     "Monthly Users Exposed",
#     min_value=100000,
#     max_value=2000000,
#     value=588101,
#     step=50000
# )

# aov = st.sidebar.slider(
#     "Average Order Value (₹)",
#     min_value=100,
#     max_value=5000,
#     value=1000,
#     step=100
# )

# ad_spend = st.sidebar.slider(
#     "Monthly Ad Spend (₹)",
#     min_value=100000,
#     max_value=5000000,
#     value=1500000,
#     step=100000
# )

# # ---------------------------
# # Core Calculations
# # ---------------------------
# incremental_conversions = abs_lift * traffic
# rev_expected = incremental_conversions * aov

# conv_low = lift_low * traffic
# conv_high = lift_high * traffic

# rev_low = conv_low * aov
# rev_high = conv_high * aov

# roi = (rev_expected - ad_spend) / ad_spend

# # ---------------------------
# # KPI Metrics
# # ---------------------------
# st.subheader("📈 Key Experiment Metrics")

# col1, col2, col3 = st.columns(3)

# col1.metric(
#     "Absolute Lift",
#     f"{abs_lift:.4f}",
#     f"{abs_lift*100:.2f}% uplift"
# )

# col2.metric(
#     "Incremental Conversions",
#     f"{int(incremental_conversions):,}"
# )

# col3.metric(
#     "Expected Revenue Uplift",
#     f"₹{int(rev_expected):,}"
# )

# # ---------------------------
# # Scenario Analysis
# # ---------------------------
# st.subheader("💰 Revenue Impact Scenarios")

# sc1, sc2, sc3 = st.columns(3)

# sc1.metric(
#     "Conservative Scenario",
#     f"₹{int(rev_low):,}",
#     help="Lower bound using confidence interval"
# )

# sc2.metric(
#     "Expected Scenario",
#     f"₹{int(rev_expected):,}",
#     help="Point estimate based on observed lift"
# )

# sc3.metric(
#     "Optimistic Scenario",
#     f"₹{int(rev_high):,}",
#     help="Upper bound using confidence interval"
# )

# # ---------------------------
# # ROI Section
# # ---------------------------
# st.subheader("📊 Return on Investment (ROI)")

# roi_color = "green" if roi > 0 else "red"

# st.markdown(
#     f"<h2 style='color:{roi_color}'>ROI: {roi:.2f}</h2>",
#     unsafe_allow_html=True
# )

# st.markdown(
# """
# **Interpretation**
# - ROI > 0 → Campaign is profitable  
# - ROI = 0 → Break-even  
# - ROI < 0 → Campaign needs optimization or cost reduction
# """
# )

# # ---------------------------
# # Executive Summary
# # ---------------------------
# st.subheader("🧠 Executive Decision Summary")

# st.markdown(f"""
# - Ads improve conversion rate by **{abs_lift*100:.2f}%**
# - Expected incremental conversions: **{int(incremental_conversions):,}**
# - Expected revenue uplift: **₹{int(rev_expected):,}**
# - Conservative revenue estimate: **₹{int(rev_low):,}**

# ### Recommendation
# The advertisement campaign demonstrates strong statistical and economic impact.  
# Even under conservative assumptions, revenue uplift remains substantial.
# """)

# #######################################################################################################

# # import streamlit as st
# # import numpy as np
# # import pandas as pd
# # import matplotlib.pyplot as plt

# # # ---------------------------
# # # Page Config
# # # ---------------------------
# # st.set_page_config(
# #     page_title="A/B Test Impact Simulator",
# #     page_icon="📊",
# #     layout="wide",
# # )

# # # ---------------------------
# # # Custom Styling
# # # ---------------------------
# # st.markdown("""
# # <style>
# # body {
# #     background-color: #0e1117;
# #     color: #e6edf3;
# # }
# # .metric-card {
# #     background: linear-gradient(135deg, #1f2937, #111827);
# #     padding: 20px;
# #     border-radius: 16px;
# #     box-shadow: 0px 8px 20px rgba(0,0,0,0.4);
# # }
# # .kpi-title {
# #     font-size: 14px;
# #     color: #9ca3af;
# # }
# # .kpi-value {
# #     font-size: 28px;
# #     font-weight: bold;
# #     color: #f9fafb;
# # }
# # .section-title {
# #     font-size: 22px;
# #     font-weight: 600;
# #     margin-top: 20px;
# #     margin-bottom: 10px;
# # }
# # </style>
# # """, unsafe_allow_html=True)

# # # ---------------------------
# # # Title
# # # ---------------------------
# # st.markdown("# 🚀 Experimentation Impact Simulator")
# # st.markdown(
# # """
# # A decision-support dashboard that translates A/B test lift into **incremental conversions, revenue uplift, and ROI**.  
# # Adjust assumptions to simulate realistic rollout scenarios.
# # """
# # )

# # # ---------------------------
# # # Fixed Experiment Results
# # # ---------------------------
# # cr_ad = 0.025547
# # cr_psa = 0.017854
# # abs_lift = cr_ad - cr_psa

# # lift_low = 0.025135 - 0.019546
# # lift_high = 0.025958 - 0.016162

# # # ---------------------------
# # # Sidebar Controls
# # # ---------------------------
# # st.sidebar.header("⚙️ Business Assumptions")

# # traffic = st.sidebar.slider(
# #     "Monthly Users Exposed",
# #     100_000, 2_000_000, 588_101, step=50_000
# # )

# # aov = st.sidebar.slider(
# #     "Average Order Value (₹)",
# #     100, 5000, 1000, step=100
# # )

# # ad_spend = st.sidebar.slider(
# #     "Monthly Ad Spend (₹)",
# #     100_000, 5_000_000, 1_500_000, step=100_000
# # )

# # # ---------------------------
# # # Core Calculations
# # # ---------------------------
# # incremental_conversions = abs_lift * traffic
# # rev_expected = incremental_conversions * aov

# # conv_low = lift_low * traffic
# # conv_high = lift_high * traffic

# # rev_low = conv_low * aov
# # rev_high = conv_high * aov

# # roi = (rev_expected - ad_spend) / ad_spend

# # # ---------------------------
# # # KPI Cards Row
# # # ---------------------------
# # st.markdown('<div class="section-title">📈 Experiment Performance Overview</div>', unsafe_allow_html=True)

# # col1, col2, col3, col4 = st.columns(4)

# # with col1:
# #     st.markdown(f"""
# #     <div class="metric-card">
# #         <div class="kpi-title">Absolute Lift</div>
# #         <div class="kpi-value">{abs_lift*100:.2f}%</div>
# #     </div>
# #     """, unsafe_allow_html=True)

# # with col2:
# #     st.markdown(f"""
# #     <div class="metric-card">
# #         <div class="kpi-title">Incremental Conversions</div>
# #         <div class="kpi-value">{int(incremental_conversions):,}</div>
# #     </div>
# #     """, unsafe_allow_html=True)

# # with col3:
# #     st.markdown(f"""
# #     <div class="metric-card">
# #         <div class="kpi-title">Expected Revenue</div>
# #         <div class="kpi-value">₹{int(rev_expected):,}</div>
# #     </div>
# #     """, unsafe_allow_html=True)

# # with col4:
# #     roi_color = "#16a34a" if roi > 0 else "#dc2626"
# #     st.markdown(f"""
# #     <div class="metric-card">
# #         <div class="kpi-title">ROI</div>
# #         <div class="kpi-value" style="color:{roi_color}">{roi:.2f}</div>
# #     </div>
# #     """, unsafe_allow_html=True)

# # # ---------------------------
# # # Scenario Comparison
# # # ---------------------------
# # st.markdown('<div class="section-title">💰 Revenue Scenario Analysis</div>', unsafe_allow_html=True)

# # scenario_df = pd.DataFrame({
# #     "Scenario": ["Conservative", "Expected", "Optimistic"],
# #     "Revenue": [rev_low, rev_expected, rev_high]
# # })

# # fig, ax = plt.subplots(figsize=(8, 4))
# # ax.bar(scenario_df["Scenario"], scenario_df["Revenue"])
# # ax.set_ylabel("Revenue (₹)")
# # ax.set_title("Projected Revenue Impact Across Scenarios")
# # st.pyplot(fig)

# # # ---------------------------
# # # Detailed Insights
# # # ---------------------------
# # st.markdown('<div class="section-title">🧠 Business Interpretation</div>', unsafe_allow_html=True)

# # st.markdown(f"""
# # ### Key Insights
# # - Ads increase conversion rate by **{abs_lift*100:.2f}%**
# # - Expected additional conversions: **{int(incremental_conversions):,}**
# # - Revenue uplift ranges between **₹{int(rev_low):,}** and **₹{int(rev_high):,}**

# # ### Financial Implication
# # Even in a conservative scenario, the campaign yields strong incremental revenue,
# # indicating robust economic value beyond mere statistical significance.
# # """)

# # # ---------------------------
# # # ROI Decision Block
# # # ---------------------------
# # st.markdown('<div class="section-title">📊 ROI Decision Guidance</div>', unsafe_allow_html=True)

# # if roi > 0:
# #     st.success("✅ Campaign is Profitable — Scaling is financially justified.")
# # else:
# #     st.error("⚠️ Campaign not profitable under current assumptions. Consider optimizing targeting or reducing spend.")

# # st.markdown(f"""
# # **Ad Spend:** ₹{ad_spend:,}  
# # **Expected Revenue:** ₹{int(rev_expected):,}  
# # **Net Profit:** ₹{int(rev_expected - ad_spend):,}
# # """)

# # # ---------------------------
# # # Footer
# # # ---------------------------
# # st.markdown("---")
# # st.caption("A/B Testing Impact Simulator • Designed for Experimentation Decision Intelligence")


# # =========================================================
# # Power Analysis & MDE Planning Simulator
# # =========================================================
# st.markdown('<div class="section-title">🧪 Experiment Design: Power & MDE Planner</div>', unsafe_allow_html=True)

# st.markdown("""
# This module helps plan future A/B tests by estimating the required sample size
# to detect a meaningful uplift with sufficient statistical power.

# Adjust the baseline conversion rate, desired MDE, and statistical power to
# simulate experiment design requirements.
# """)

# # Sidebar-style controls inside main layout
# colA, colB, colC = st.columns(3)

# with colA:
#     baseline_cr = st.slider(
#         "Baseline Conversion Rate",
#         min_value=0.001,
#         max_value=0.20,
#         value=cr_psa,
#         step=0.001,
#         format="%.3f"
#     )

# with colB:
#     mde = st.slider(
#         "Minimum Detectable Effect (Absolute)",
#         min_value=0.001,
#         max_value=0.05,
#         value=0.005,
#         step=0.001,
#         format="%.3f"
#     )

# with colC:
#     power = st.slider(
#         "Statistical Power",
#         min_value=0.70,
#         max_value=0.99,
#         value=0.80,
#         step=0.01
#     )

# alpha = 0.05  # standard significance level

# # Calculate effect size
# effect_size = proportion_effectsize(baseline_cr, baseline_cr + mde)

# analysis = NormalIndPower()
# required_n = analysis.solve_power(
#     effect_size=effect_size,
#     power=power,
#     alpha=alpha,
#     ratio=1.0,
#     alternative='two-sided'
# )

# required_n = int(np.ceil(required_n))
# total_required = required_n * 2
# estimated_days = total_required / traffic * 30  # assume monthly traffic scale

# # ---------------- KPI Output ----------------
# st.markdown("### 📊 Required Sample Size")

# k1, k2, k3 = st.columns(3)

# k1.metric(
#     "Users per Variant",
#     f"{required_n:,}"
# )

# k2.metric(
#     "Total Sample Required",
#     f"{total_required:,}"
# )

# k3.metric(
#     "Estimated Experiment Duration",
#     f"{estimated_days:.1f} days"
# )

# # Interpretation
# st.markdown(f"""
# ### Interpretation
# To detect an uplift of **{mde*100:.2f}%** from a baseline conversion rate of **{baseline_cr*100:.2f}%**
# with **{power*100:.0f}% power** and α = 0.05:

# - Each variant requires approximately **{required_n:,} users**
# - Total experiment sample ≈ **{total_required:,} users**
# - At current traffic levels, the test would run for roughly **{estimated_days:.1f} days**

# This ensures a well-powered experiment capable of reliably detecting meaningful business effects.
# """)




# # =========================================================
# # Segment-Level Uplift Explorer
# # =========================================================
# st.markdown('<div class="section-title">🔍 Segment-Level Uplift Explorer</div>', unsafe_allow_html=True)

# st.markdown("""
# This analysis uncovers **heterogeneous treatment effects** by comparing conversion lift
# across user segments. Identifying high-response segments enables targeted rollout and
# better marketing efficiency.
# """)


# df = pd.read_csv("../data/marketing_AB_processed.csv")

# # Ensure correct types
# df['converted'] = df['converted'].astype(bool)

# # ---------------------------
# # Segment Selector
# # ---------------------------
# segment_option = st.selectbox(
#     "Select Segmentation Dimension",
#     ["most ads day", "most ads hour", "daypart"]
# )

# # Show daypart key only when selected
# if segment_option == "daypart":
#     st.markdown("#### 🕒 Daypart Time Window Reference")

#     daypart_df = pd.DataFrame({
#         "Daypart": ["Morning", "Early Afternoon", "Late Afternoon", "Evening", "Night"],
#         "Time Range": ["05:00–09:59", "10:00–13:59", "14:00–17:59", "18:00–21:59", "22:00–04:59"]
#     }).reset_index(drop=True)

#     # Styled table for readability
#     st.table(daypart_df)


# # if segment_option == "daypart":
# #     st.markdown("#### 🕒 Daypart Time Window Reference (Clock View)")

# #     # Define dayparts with hour spans
# #     dayparts = ["Night", "Early Morning", "Late Morning", "Afternoon", "Evening"]
# #     hour_spans = [7, 5, 4, 4, 4]  # 5-10, 10-14, 14-18, 18-22, 22-5 (wraps around)

# #     fig, ax = plt.subplots(figsize=(4, 4))
    
# #     wedges, texts = ax.pie(
# #         hour_spans,
# #         labels=dayparts,
# #         startangle=90,
# #         counterclock=False,
# #         wedgeprops={"linewidth": 1, "edgecolor": "white"}
# #     )

# #     # Make it look more like a clock
# #     centre_circle = plt.Circle((0, 0), 0.70, fc="white")
# #     fig.gca().add_artist(centre_circle)

# #     ax.set_title("24-Hour Daypart Clock", pad=15)
# #     ax.axis("equal")  # Perfect circle

# #     st.pyplot(fig)

# # ---------------------------
# # Compute Segment Uplift
# # ---------------------------
# segment_summary = (
#     df.groupby([segment_option, "test group"])["converted"]
#     .agg(["mean", "count"])
#     .reset_index()
#     .pivot(index=segment_option, columns="test group", values="mean")
# )

# segment_summary["uplift"] = segment_summary["ad"] - segment_summary["psa"]
# segment_summary = segment_summary.sort_values("uplift", ascending=False)

# # ---------------------------
# # Visualization
# # ---------------------------
# # st.markdown("### 📊 Uplift by Segment")

# # fig, ax = plt.subplots(figsize=(10, 4))
# # ax.bar(segment_summary.index.astype(str), segment_summary["uplift"])
# # ax.set_ylabel("Absolute Conversion Lift")
# # ax.set_xlabel(segment_option)
# # ax.set_title("Heterogeneous Treatment Effect Across Segments")
# # plt.xticks(rotation=45)

# # st.pyplot(fig)

# st.markdown("### 📊 Uplift by Segment")

# fig, ax = plt.subplots(figsize=(8, 4))
# if segment_option == "most ads hour":
#     segment_summary = segment_summary.sort_values("most ads hour", ascending=True)
#     ax.plot(segment_summary.index.astype(str), segment_summary["uplift"], marker="o", linestyle="-")
#     ax.set_xlabel("Time (24h format)")
#     ax.set_ylabel("Absolute Conversion Lift")
#     ax.set_title("Hourly Conversion Uplift")
# else:
#     ax.bar(segment_summary.index.astype(str), segment_summary["uplift"])
#     # ax.set_xlabel("Daypart" if segment_option == "daypart" else "Week day")
#     ax.set_ylabel("Absolute Conversion Lift")
#     ax.set_title(f"Conversion Uplift by {"Daypart" if segment_option == "daypart" else "Week day"}")
# # ax.invert_yaxis()  # highest uplift on top

# st.pyplot(fig)

# # ---------------------------
# # Top Performing Segments
# # ---------------------------
# segment_summary = segment_summary.sort_values("uplift", ascending=False)
# top_segments = segment_summary.head(3)

# st.markdown("### 🚀 Highest Impact Segments")
# for idx, row in top_segments.iterrows():
#     if segment_option == "most ads hour":
#         st.write(
#             f"**{idx:02d}:00 hr** → Lift: {row['uplift']*100:.2f}%"
#         )
#     else:
#         st.write(
#             f"**{idx}** → Lift: {row['uplift']*100:.2f}%"
#         )

# # ---------------------------
# # Interpretation
# # ---------------------------
# st.markdown("""
# ### Interpretation

# Different user segments respond differently to advertisements.  
# High-uplift segments indicate where ads are most persuasive, while low or negative
# uplift segments may signal ad fatigue or poor targeting.

# This insight enables:
# - Targeted campaign optimization
# - Budget reallocation to high-performing segments
# - Improved overall ROI without increasing spend
# """)




# import numpy as np

# st.markdown("## 🧠 Bayesian Uplift Simulation")

# with st.expander("What is this? (Click to expand)"):
#     st.write("""
#     We model conversion rates using Bayesian inference.
    
#     - Prior: Beta(1,1) → uniform belief about conversion rate
#     - Posterior: Beta(conversions + 1, non-conversions + 1)
    
#     We simulate thousands of draws from both posteriors to estimate:
#     - Probability Test > Control
#     - Distribution of uplift
#     - Credible interval for uplift
    
#     This answers: “How confident are we that the experiment is truly better?”
#     """)



# conversion_rates = df.groupby("test group")["converted"].agg(["mean", "count", "sum"])
# conversion_rates.rename(columns={"mean": "conversion_rate", "sum": "total_conversions"}, inplace=True)

# test_conversions = conversion_rates.loc["ad", "total_conversions"]
# test_users = conversion_rates.loc["ad", "count"]
# control_conversions = conversion_rates.loc["psa", "total_conversions"]
# control_users = conversion_rates.loc["psa", "count"]

# # Extract counts
# conv_test = int(test_conversions)
# n_test = int(test_users)
# conv_ctrl = int(control_conversions)
# n_ctrl = int(control_users)

# # Posterior parameters
# alpha_test = conv_test + 1
# beta_test = n_test - conv_test + 1

# alpha_ctrl = conv_ctrl + 1
# beta_ctrl = n_ctrl - conv_ctrl + 1

# # Simulation
# simulations = 100_000
# test_samples = np.random.beta(alpha_test, beta_test, simulations)
# ctrl_samples = np.random.beta(alpha_ctrl, beta_ctrl, simulations)

# uplift_samples = test_samples - ctrl_samples

# prob_test_beats_control = (uplift_samples > 0).mean()
# credible_interval = np.percentile(uplift_samples, [2.5, 97.5])
# mean_uplift = uplift_samples.mean()

# # Display results
# col1, col2, col3 = st.columns(3)

# col1.metric(
#     "P(Treatment > Control)",
#     f"{prob_test_beats_control:.3f}"
# )

# col2.metric(
#     "Mean Uplift (Bayesian)",
#     f"{mean_uplift*100:.2f}%"
# )

# col3.metric(
#     "95% Credible Interval",
#     f"[{credible_interval[0]*100:.2f}%, {credible_interval[1]*100:.2f}%]"
# )



# import matplotlib.pyplot as plt

# st.markdown("### 📊 Posterior Distribution of Conversion Rates")

# fig = plt.figure(figsize=(8, 4))

# plt.hist(test_samples, bins=100, density=True, alpha=0.6, label="Treatment")
# plt.hist(ctrl_samples, bins=100, density=True, alpha=0.6, label="Control")

# plt.title("Posterior Distributions: Treatment vs Control")
# plt.xlabel("Conversion Rate")
# plt.ylabel("Density")
# plt.legend()

# st.pyplot(fig)


# st.markdown("### 📈 Posterior Distribution of Uplift")

# fig2 = plt.figure(figsize=(8, 4))

# plt.hist(uplift_samples, bins=100, density=True, alpha=0.8)
# plt.axvline(0, linestyle="--")

# plt.title("Distribution of Conversion Rate Uplift (Treatment - Control)")
# plt.xlabel("Uplift")
# plt.ylabel("Density")

# st.pyplot(fig2)


# st.markdown("### 🧾 Interpretation")

# st.write(f"""
# - Probability Treatment beats Control: **{prob_test_beats_control:.3f}**
# - Mean expected uplift: **{mean_uplift*100:.2f}%**
# - 95% credible interval: **[{credible_interval[0]*100:.2f}%, {credible_interval[1]*100:.2f}%]**

# ### Business Meaning
# Instead of asking *“Is it statistically significant?”*, we ask:

# > “What is the probability this experiment actually improves conversions?”

# If this probability > 0.95, the experiment is very likely beneficial in production.
# """)