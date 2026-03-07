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
    page_title="A/B Experiment Impact Dashboard",
    layout="wide"
)

# --------------------------------------------------
# Global Theme Styling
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
    value=580000,
    step=10000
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
st.markdown("## A/B Experiment Impact Dashboard", unsafe_allow_html=True)
# st.subheader("Evaluate the business impact of your marketing A/B test with real-time financial projections and insights.")

# --------------------------------------------------
# KPI Tiles
# --------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Absolute Conversion Lift</div>
        <div class="metric-value">{abs_lift:.4f}</div>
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

    round_off = 1_000_000

    if all(r < round_off for r in revenues):
        round_off = 1000

    revenues_m = [r / round_off for r in revenues]

    fig.add_trace(
        go.Bar(
            x=scenarios,
            y=revenues_m,
            text=[f"₹{v:.2f}{'M' if round_off == 1_000_000 else 'K'}" for v in revenues_m],   # text labels
            textposition="outside",                   # place above bars
            marker=dict(color=['#E07A5F', '#E07A5F', '#E07A5F']),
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


# Add Horizontal line
st.markdown("<hr style='border:1px solid #374151'>", unsafe_allow_html=True)

# st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)


# --------------------------------------------------
# Tabs for Deep Analysis
# --------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "Experiment Design",
    "Segment Uplift",
    "Bayesian Evidence"
])

# ---------------- Experiment Design ----------------
with tab1:
    colA, colB, colC = st.columns(3)

    baseline_cr = colA.slider("Baseline Conversion Rate", 0.001, 0.20, cr_psa, step=0.001, help="Current conversion rate of the control group before the experiment.")
    mde = colB.slider("Minimum Detectable Effect", 0.001, 0.05, 0.005, step=0.001, help="Smallest uplift in conversion rate you want the experiment to reliably detect.")
    power = colC.slider("Statistical Power", 0.70, 0.99, 0.80, step=0.01, help="Probability that the test detects a real effect if it exists.")

    effect_size = proportion_effectsize(baseline_cr, baseline_cr + mde)
    analysis = NormalIndPower()
    required_n = int(np.ceil(analysis.solve_power(effect_size=effect_size, power=power, alpha=0.05)))

    total_required = required_n * 2
    estimated_days = total_required / traffic * 30

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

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
                text=[f"{v:.3f}" for v in segment_summary["uplift"]],   # text labels
                textposition="outside",                   # place above bars
                marker=dict(color="#E07A5F"),
                hovertemplate="<b>Segment:</b> %{x}<br><b>Lift:</b> %{y:.3f}<extra></extra>",
            )
        )

        x_title = "Segment"

    # Layout styling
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

    n_samples = 1_000_000

    test_samples = np.random.beta(conv_test+1, n_test-conv_test+1, n_samples)
    ctrl_samples = np.random.beta(conv_ctrl+1, n_ctrl-conv_ctrl+1, n_samples)
    uplift_samples = test_samples - ctrl_samples

    prob = (uplift_samples > 0).mean()
    ci = np.percentile(uplift_samples, [2.5, 97.5])
    mean_uplift = uplift_samples.mean()

    b1, b2, b3 = st.columns(3)
    b1.metric("P(Treatment > Control)", f"{prob:.3f}", help="Probability that the treatment group has a higher conversion rate than the control group based on the posterior distribution.")
    b2.metric("Mean Uplift", f"{mean_uplift:.3f}", help="Average conversion rate uplift estimated from the posterior distribution of the difference between treatment and control.")
    b3.metric("95% Credible Interval", f"[{ci[0]:.3f}, {ci[1]:.3f}]", help="Range within which the true conversion uplift lies with 95% probability")

    plt.style.use("dark_background")
    fig3, ax3 = plt.subplots(figsize=(8,4), facecolor="#0B0F17")
    ax3.set_facecolor("#121826")
    ax3.hist(uplift_samples, bins=100, density=True, color="#4F7DF3")
    ax3.axvline(0, linestyle="--", color="#9CA3AF")
    # ax3.tick_params(colors="#9CA3AF")
    ax3.spines[:].set_color("#374151")
    ax3.set_xlabel("Conversion Rate Uplift")
    ax3.set_ylabel("Density")

    st.pyplot(fig3)