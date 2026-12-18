"""Interactive reader for locally verified aggregate reports."""

from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from increment.evidence import aggregate
from increment.experiments.power import binary_power, binary_size

ROOT = Path(__file__).resolve().parents[1]
INK, TEAL, BLUE, GOLD = "#15383F", "#107768", "#4A68AD", "#AC5A28"
PALETTE = [TEAL, BLUE, GOLD, "#97557A", "#64777A"]
st.set_page_config(page_title="Increment · Campaign evidence", layout="wide")
st.html("""
<style>
.block-container {max-width:1220px; padding-top:3.6rem; padding-bottom:3rem}
header[data-testid="stHeader"] {background:transparent}
div[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums; font-weight:550}
div[data-testid="stMetricLabel"] p {color:#486066}
div[data-testid="stVerticalBlockBorderWrapper"] {background:#fff}
[data-testid="stMain"] h1 {font-family:Georgia,serif; font-weight:400;
letter-spacing:-.025em; font-size:clamp(32px,3.3vw,44px); padding:.2rem 0}
[data-testid="stMain"] h3 {font-weight:600;font-size:1.14rem}
.brand {display:flex;align-items:center;justify-content:space-between;
padding:0 0 15px; border-bottom:1px solid #D2DDDA; gap:12px}
.brand strong {font-size:23px;letter-spacing:-.8px;display:flex;align-items:center}
.glyph {display:inline-block; width:25px; height:24px; margin-right:10px;
background:linear-gradient(90deg,#8EBEB1 26%,transparent 26% 37%,#358877 37% 63%,
transparent 63% 74%,#095A53 74%);clip-path:polygon(0 62%,37% 62%,37% 31%,74% 31%,
74% 0,100% 0,100% 100%,0 100%)}
.brand span,.eyebrow {font-size:11px; font-weight:650;letter-spacing:1.45px;
text-transform:uppercase;color:#26685F}
.eyebrow {padding-top:14px}
.note {border-left:3px solid #167767;background:#E8F3EE;padding:14px 18px;
color:#174D45;font-size:15px;line-height:1.55;border-radius:0 6px 6px 0}
</style>
<div class="brand"><strong><i class="glyph"></i>Increment</strong>
<span>Customer experiments &nbsp; / &nbsp; Email marketing</span></div>
""")
pages = ["Experiment", "Design", "Diagnostics", "Causal models", "Uplift", "Policy"]
page = st.segmented_control(
    "Analysis",
    pages,
    default=pages[0],
    required=True,
    label_visibility="collapsed",
    width="stretch",
)


def heading(label, title, desc):
    st.html(f'<div class="eyebrow">{escape(label)}</div>')
    st.title(title)
    st.write(desc)


def note(message):
    st.html(f'<div class="note">{escape(message)}</div>')


def kpis(*items):
    for col, (label, value) in zip(st.columns(len(items)), items, strict=True):
        col.metric(label, value, border=True)


def plot(fig, y_label="", x_label="", height=320):
    fig.update_layout(
        height=height,
        template="simple_white",
        margin=dict(l=8, r=18, t=16, b=8),
        font=dict(color=INK, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=PALETTE,
        legend=dict(orientation="h", y=-0.25),
        hovermode="closest",
    )
    fig.update_xaxes(title=x_label, showline=False, ticks="")
    fig.update_yaxes(
        title=y_label,
        showgrid=True,
        gridcolor="#E4EAE8",
        zeroline=True,
        zerolinecolor="#B7C4C0",
        showline=False,
        ticks="",
    )
    st.plotly_chart(
        fig,
        theme=None,
        width="stretch",
        config={"displayModeBar": False},
        alt=y_label or x_label or "Arm outcomes by assigned campaign",
    )


def design():
    heading(
        "Prospective design  /  Independent groups",
        "Plan a fixed-horizon test",
        "Size a future experiment using assumed rates. These inputs are illustrative.",
    )
    a, b, c, d = st.columns(4)
    base = a.number_input("Baseline (%)", 0.0, 100.0, 2.0, 0.25) / 100
    mde = b.number_input("Absolute MDE (pp)", 0.0, 100.0, 0.5, 0.1) / 100
    alpha = c.number_input("Family alpha", 0.001, 0.2, 0.05, 0.005, format="%.3f")
    target = d.number_input("Power", 0.5, 0.99, 0.8, 0.05)
    family = st.radio(
        "Comparisons",
        ["Two emails vs control", "One email vs control"],
        horizontal=True,
        label_visibility="collapsed",
    )
    count = 2 if family.startswith("Two") else 1
    try:
        n, _ = binary_size(base, mde, alpha / count, target)
    except ValueError:
        st.warning("Enter a positive baseline and MDE with a combined rate below 100%.")
        return
    kpis(
        ("Per arm", f"{n:,}"),
        ("Total assignments", f"{(count + 1) * n:,}"),
        ("Test alpha", f"{alpha / count:.3f}"),
    )
    sizes = sorted({max(2, int(n * i / 20)) for i in range(3, 37)})
    powers = [binary_power(base, mde, x, x, alpha / count) for x in sizes]
    fig = go.Figure(
        go.Scatter(x=sizes, y=powers, mode="lines", line=dict(width=3, color=TEAL))
    )
    fig.add_scatter(
        x=[sizes[0], n, n],
        y=[target, target, 0],
        mode="lines",
        line=dict(color=GOLD, dash="dot"),
    )
    fig.update_layout(showlegend=False)
    fig.update_yaxes(range=[0, 1.03], tickformat=".0%")
    plot(fig, "Power", "Assignments per arm")
    st.caption(
        "Equal group sizes · Two-sided normal approximation · "
        "Conservative Bonferroni planning for two comparisons. "
        "Historical conversion tests use Holm correction. Validate rare "
        "events by simulation."
    )


def experiment(data):
    if not data["diagnostics"]["passed"]:
        st.warning("Resolve design diagnostics before interpreting arm outcomes.")
        return
    heading(
        "Historical randomized  /  Confirmatory sample",
        "Did the email change purchasing?",
        "Two-week outcomes by assigned campaign. All assigned records "
        "count, including non-visitors.",
    )
    metric = st.radio(
        "Endpoint",
        ["Conversion", "Spend"],
        horizontal=True,
        label_visibility="collapsed",
    )
    rates = metric == "Conversion"
    arms = data["arms"]
    effects = [r for r in data["effects"] if r["metric"] == metric.lower()]
    main = effects[0]

    def display(x):
        return f"{x * 100:+.2f} pp" if rates else f"${x:+.2f}"

    kpis(
        ("Assigned records", f"{data['n']:,}"),
        ("Men’s vs control", display(main["difference"])),
        ("Women’s vs control", display(effects[1]["difference"])),
    )
    left, right = st.columns([5, 6], gap="large")
    with left:
        st.subheader("Rate by campaign" if rates else "Spend per assigned customer")
        values = [a[metric.lower()] for a in arms]
        labels = [a["arm"].replace(" E-Mail", " email") for a in arms]
        bars = go.Figure(
            go.Bar(
                x=labels,
                y=values,
                marker_color=["#92A7A5", TEAL, BLUE],
                width=0.56,
                text=[f"{x:.2%}" if rates else f"${x:.2f}" for x in values],
                textposition="outside",
                cliponaxis=False,
            )
        )
        bars.update_yaxes(
            tickformat=".1%" if rates else "$.2f",
            rangemode="tozero",
            range=[0, max(values) * 1.25],
        )
        plot(bars, height=260)
    with right:
        st.subheader("Difference from no email")
        for r in effects:
            text = f"Holm p = {r['holm_p']:.4g}" if rates else "Secondary endpoint"
            with st.container(border=True):
                st.markdown(f"**{r['arm']}**　{display(r['difference'])}")
                st.caption(
                    f"95% CI  {display(r['low'])} to {display(r['high'])} · {text}"
                )
        st.caption(
            "Intervals are marginal. pp means percentage points."
            if rates
            else "Welch intervals on mean spend, including zero spend."
        )
    if rates:
        verdict = "cleared" if main["holm_p"] < 0.05 else "did not clear"
        note(
            f"The primary comparison {verdict} the 5% familywise threshold. "
            "The campaign label describes merchandise. It does not identify "
            "customer gender."
        )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Campaign": a["arm"],
                    "Assigned": a["n"],
                    "Purchases": a["conversions"],
                    "Conversion": f"{a['conversion']:.2%}",
                    "Mean spend": f"${a['spend']:.3f}",
                }
                for a in arms
            ]
        ),
        hide_index=True,
    )
    with st.expander("Resampling and precision checks"):
        st.caption(
            "Supplementary checks on the same sample. Adjustments use "
            "pre-campaign history."
        )
        for key in ("resampling", "adjustment"):
            st.dataframe(pd.DataFrame(data[key]), hide_index=True)


def diagnostics(data):
    d = data["diagnostics"]
    heading(
        "Historical randomized  /  Assignment integrity",
        "Check the experimental design",
        "The publisher describes equal assignment probabilities. Record "
        "keys cannot verify household independence.",
    )
    kpis(
        ("Sample ratio p", f"{d['srm_p']:.4f}"),
        ("Largest absolute SMD", f"{d['max_abs_smd']:.3f}"),
        ("Design gate", "Pass" if d["passed"] else "Review"),
    )
    counts = d["counts"]
    fig = go.Figure(
        go.Bar(
            y=list(counts),
            x=list(counts.values()),
            orientation="h",
            marker_color=TEAL,
            text=list(counts.values()),
            textposition="inside",
        )
    )
    fig.add_scatter(
        x=[data["n"] / 3] * len(counts),
        y=list(counts),
        mode="lines+markers",
        line=dict(color=GOLD, dash="dash"),
    )
    fig.update_layout(showlegend=False)
    plot(fig, "", "Assigned records · dashed line marks expected count", 250)
    note(
        "Review SRM below 0.01 or absolute standardized mean differences "
        "of at least 0.10."
        "Passing these checks cannot establish randomization or identify "
        "actual email delivery."
    )
    st.subheader("Independent samples")
    st.table(
        pd.DataFrame(
            {
                "Use": [
                    "Training and exploration",
                    "Validation",
                    "Confirmatory",
                    "Policy evaluation",
                ],
                "Records": [25600, 9600, 16000, 12800],
                "Share": ["40%", "15%", "25%", "20%"],
            }
        ),
        hide_index=True,
    )


def causal(data):
    heading(
        "Synthetic benchmark  /  Known effects",
        "Compare estimators against truth",
        "Repeated synthetic experiments separate estimation error from "
        "historical sampling uncertainty.",
    )
    rows = pd.DataFrame(data["results"])
    options = list(rows.scenario.unique())
    scenario = st.selectbox(
        "Data-generating scenario", options, index=options.index("confounded")
    )
    sizes = sorted(rows.n.unique().tolist())
    size = st.radio(
        "Units per simulation", sizes, index=len(sizes) - 1, horizontal=True
    )
    sample = rows[(rows.scenario == scenario) & (rows.n == size)]
    first = sample.iloc[0]
    kpis(
        ("True effect", f"{first.truth:.2%}"),
        ("Units per trial", f"{first.n:,}"),
        ("Repetitions", f"{first.repetitions:,}"),
    )
    st.subheader("Average estimated effect")
    fig = go.Figure(
        go.Bar(
            x=sample.estimator,
            y=sample.estimate,
            marker_color=TEAL,
            text=[f"{x:.2%}" for x in sample.estimate],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.add_scatter(
        x=sample.estimator,
        y=[first.truth] * len(sample),
        mode="lines+markers",
        line=dict(color=GOLD, dash="dot"),
        name="True effect",
    )
    fig.update_layout(showlegend=False)
    if scenario in ("poor_overlap", "hidden"):
        st.warning("Adjusted results withheld. The naive difference is descriptive.")
    fig.update_yaxes(tickformat=".1%")
    plot(fig, "Effect · dotted line marks truth")
    st.dataframe(
        sample[["estimator", "bias", "bias_mcse", "rmse", "coverage", "coverage_mcse"]],
        hide_index=True,
    )
    st.caption(
        "MCSE measures Monte Carlo error. Coverage is the share of "
        "intervals containing truth."
    )
    with st.expander("Overlap and identification limits"):
        st.write(
            "Do not interpret adjusted estimates causally with hidden "
            "confounding or absent overlap."
        )
        st.dataframe(pd.DataFrame(data["overlap"]), hide_index=True)


LABELS = {
    "s": "S-learner",
    "t": "T-learner",
    "forest": "Causal forest",
    "random": "Random",
    "conversion": "Conversion ranking",
    "none": "No contact",
    "all": "All · unconstrained",
    "uplift": "Uplift ranking",
}


def uplift(data):
    heading(
        "Held-out evaluation  /  Men’s email vs no email",
        "Who responds to contact?",
        "The candidate was chosen on validation data. The ranking curves "
        "below use an independent sample.",
    )
    selected = data["selected"]
    score = next(row for row in data["ranking"] if row["model"] == selected)
    kpis(
        ("Eligible records", f"{data['n']:,}"),
        ("Frozen candidate", LABELS[selected]),
        ("Qini area", f"{score['qini']:.5f}"),
    )
    mode = st.radio(
        "Curve",
        ["Incremental conversions", "Above random"],
        horizontal=True,
        label_visibility="collapsed",
    )
    curves = pd.DataFrame(data["curves"])
    fig = go.Figure()
    for i, name in enumerate([selected, "random", "conversion", "s", "t", "forest"]):
        if i > 0 and name == selected:
            continue
        group = curves[curves.model == name]
        y = group.gain if mode.startswith("Incremental") else group.qini
        fig.add_scatter(
            x=group.coverage,
            y=1000 * y,
            name=LABELS[name],
            mode="lines",
            line=dict(
                width=3 if i == 0 else 1.7,
                color=TEAL
                if i == 0
                else {
                    "random": "#64696A",
                    "conversion": GOLD,
                    "s": "#856192",
                    "t": BLUE,
                    "forest": "#BB5E91",
                }[name],
                dash="dot" if name == "random" else "solid",
            ),
        )
    fig.update_xaxes(tickformat=".0%")
    plot(fig, "Estimated conversions per 1,000 eligible", "Coverage", 375)
    note(
        f"95% Qini CI [{score['qini_low']:.5f}, {score['qini_high']:.5f}]. "
        "Qini measures ranking above random contact. Use the policy page "
        "to compare value at a fixed budget."
    )
    st.subheader("Calibration by score quintile")
    st.caption(
        "First bin has the highest predicted uplift. Observed differences "
        "use both assigned groups."
    )
    bins = pd.DataFrame(data["calibration"])
    st.dataframe(bins[bins.model == selected].drop(columns="model"), hide_index=True)
    with st.expander("All held-out rankings and synthetic benchmarks"):
        st.dataframe(pd.DataFrame(data["ranking"]), hide_index=True)
        st.caption(
            "Conditional-effect RMSE below uses a separate synthetic "
            "data-generating process."
        )
        st.dataframe(pd.DataFrame(data["synthetic"]), hide_index=True)


def policy(data):
    heading(
        "Estimated policy value  /  Fixed scenarios",
        "How should a limited budget be used?",
        "Compare predeclared scenarios on held-out records. Costs and "
        "conversion values are illustrative.",
    )
    rows = data["policies"]
    a, b = st.columns(2)
    caps = sorted({p["cap"] for p in rows})
    costs = sorted({p["cost"] for p in rows})
    cap = a.selectbox(
        "Contact budget (% of eligible records)",
        caps,
        caps.index(data["coverage"]),
        format_func=lambda x: f"{x:.0%}",
    )
    cost = b.selectbox(
        "Assumed cost per contact",
        costs,
        costs.index(data["cost"]),
        format_func=lambda x: f"${x:.2f}",
    )
    subset = [p for p in rows if p["cap"] == cap and p["cost"] == cost]
    main = next(p for p in subset if p["model"] == "uplift")
    kpis(
        ("Contacts under uplift", f"{main['k']:,} of {data['n']:,}"),
        ("Budget ceiling", f"${int(data['n'] * cap) * cost:,.2f}"),
        ("Assumed value per purchase", f"${data['value']:.2f}"),
    )
    st.subheader("Net benefit per 1,000 eligible customers")
    st.caption(
        "Dollar estimates versus no contact · 95% paired whole-record "
        "bootstrap intervals"
    )
    fig = go.Figure()
    for r in subset:
        if r["model"] == "all":
            continue
        label = LABELS[r["model"]]
        color = TEAL if r["model"] == "uplift" else "#597587"
        fig.add_scatter(
            x=[1000 * r["net_low"], 1000 * r["net_high"]],
            y=[label] * 2,
            mode="lines",
            line=dict(color=color, width=3),
            showlegend=False,
        )
        fig.add_scatter(
            x=[1000 * r["net"]],
            y=[label],
            mode="markers",
            marker=dict(color=color, size=12),
            showlegend=False,
        )
    fig.add_vline(x=0, line_dash="dot", line_color=GOLD)
    plot(fig, "", "Estimated dollars", 240)
    delta = main["net_vs_random"]
    note(
        f"Uplift minus random per 1,000 eligible customers is ${1000 * delta:,.2f} "
        f"(95% CI ${1000 * main['net_vs_random_low']:,.2f} to "
        f"${1000 * main['net_vs_random_high']:,.2f}). Assumed costs apply."
    )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Rule": LABELS[r["model"]],
                    "Contacts": r["k"],
                    "Coverage": f"{r['coverage']:.1%}",
                    "Estimated purchases / 1k": f"{1000 * r['gain']:+.2f}",
                    "Net $ / 1k": f"{1000 * r['net']:+.2f}",
                    "Break-even cost": (
                        f"${r['break_even']:.2f}"
                        if r["break_even"] is not None
                        else "—"
                    ),
                }
                for r in subset
            ]
        ),
        hide_index=True,
    )
    st.caption(
        "Only positive predicted net value qualifies. Random and "
        "conversion rules match the actual contact count. All contact is "
        "an unconstrained reference. Do not choose a new policy using this "
        "test sample."
    )


try:
    if page == "Design":
        design()
    else:
        name = {
            "Experiment": "experiments",
            "Diagnostics": "experiments",
            "Causal models": "causal",
            "Uplift": "targeting",
            "Policy": "targeting",
        }[page]
        data = aggregate(ROOT, name)
        {
            "Experiment": experiment,
            "Diagnostics": diagnostics,
            "Causal models": causal,
            "Uplift": uplift,
            "Policy": policy,
        }[page](data)
except (
    OSError,
    ValueError,
    KeyError,
    TypeError,
    IndexError,
    StopIteration,
    AttributeError,
):
    st.warning(
        "Verified results are unavailable for this view. Check the local "
        "release manifest and report files."
    )
st.divider()
st.caption(
    "INCREMENT   /   Offline study    ·    Kevin Hillstrom, "
    "MineThatData (2008)    ·    No live traffic"
)
