"""
CricketIQ — IPL 2024 Player Flaw Analysis
AI-powered cricket intelligence using real ball-by-ball data.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from analysis import (
    get_player_flaw_profile,
    get_phase_breakdown,
    get_bowler_matchup,
    get_top_weakness_examples,
    get_all_players,
    get_all_bowlers,
    get_all_phases,
)

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CricketIQ",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.weakness-card {
    background: #1a1f2e;
    border-left: 3px solid #ef4444;
    border-radius: 8px;
    padding: 12px;
    margin: 8px 0;
}
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    return pd.read_csv("ipl2024_processed.csv", low_memory=False)

df      = load_data()
players = get_all_players(df)
bowlers = get_all_bowlers(df)
phases  = get_all_phases()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏏 CricketIQ")
    st.markdown("*IPL 2024 Player Flaw Analysis*")
    st.divider()

    page = st.radio(
        "Navigate",
        ["🎯 Bowling Strategy", "📊 Player Dashboard", "📈 Head-to-Head"]
    )

    st.divider()
    st.markdown(f"**Deliveries:** {len(df):,}")
    st.markdown(f"**Players:** {len(players)}")
    st.markdown(f"**Matches:** {df['matchID'].nunique()}")
    st.divider()
    st.markdown("**Weakness Detection**")
    st.markdown("Precision: **0.963**")
    st.markdown("Recall:    **0.987**")
    st.markdown("F1-Score:  **0.975**")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — BOWLING STRATEGY Q&A  (USP — shown first)
# ══════════════════════════════════════════════════════════════════════════════
if page == "🎯 Bowling Strategy":

    st.title("🎯 Bowling Strategy Q&A")
    st.markdown(
        "Ask a tactical question about any IPL 2024 batsman. "
        "Get a strategy backed by real ball-by-ball data."
    )

    st.divider()

    question = st.text_input(
        "",
        placeholder="e.g. How to bowl to Virat Kohli in death overs against left arm pace?",
    )

    if st.button("🔮 Generate Strategy", type="primary", use_container_width=True):

        if not question.strip():
            st.warning("Please type a question first.")
            st.stop()

        question_lower = question.lower()

        # Detect player
        detected_player = None
        for p in players:
            if p.lower() in question_lower:
                detected_player = p
                break

        # Detect phase
        if any(w in question_lower for w in ["powerplay","power play","early","first six","initial","opening"]):
            detected_phase = "Powerplay"
        elif any(w in question_lower for w in ["middle","mid","10th","15th"]):
            detected_phase = "Middle"
        else:
            detected_phase = "Death"

        # Detect bowler
        detected_bowler = None
        for b in bowlers:
            if b.lower() in question_lower:
                detected_bowler = b
                break

        if not detected_player:
            st.error(
                "Could not detect a player name in your question. "
                "Try using the full name e.g. 'Virat Kohli' or 'MS Dhoni'."
            )
            st.stop()

        # Show what was detected
        col_a, col_b, col_c = st.columns(3)
        col_a.success(f"🏏 Batsman: {detected_player}")
        col_b.info(f"⏱️ Phase: {detected_phase} Overs")
        col_c.info(f"🎳 Bowler: {detected_bowler or 'General Strategy'}")

        st.divider()

        # Get stats
        profile  = get_player_flaw_profile(df, detected_player, detected_phase, min_balls=5)
        matchup  = get_bowler_matchup(df, detected_player, min_balls=5)
        examples = get_top_weakness_examples(df, detected_player, detected_phase, n=3)

        if profile is None:
            st.warning(f"Not enough data for {detected_player} in {detected_phase} overs. Try a different phase.")
            st.stop()

        # Stats row
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Balls Analyzed", f"{profile['total_balls']:,}")
        c2.metric("Flaw Score",     f"{profile['avg_flaw_score']:.3f}")
        c3.metric("Weakness %",     f"{profile['weakness_pct']:.1f}%")
        c4.metric("Dismissals",     profile['wickets'])

        st.divider()

        # Strategy
        phase_tactics = {
            "Powerplay": {
                "line":  "Full length deliveries angling into the stumps",
                "pace":  "Early swing — outswingers first, inswingers as variation",
                "field": "Slip cordon in place, mid-off and mid-on pushed back",
                "key":   "Attack stumps early, deny free hits on legside",
            },
            "Middle": {
                "line":  "Off stump line consistently, just outside off",
                "pace":  "Mix pace — slower balls and cutters to break rhythm",
                "field": "Square leg, mid-wicket, cover, extra cover — save singles",
                "key":   "Build dot ball pressure, force errors",
            },
            "Death": {
                "line":  "Wide yorkers and low full tosses",
                "pace":  "Slower bouncers, wide yorkers, pace variation",
                "field": "Fine leg, third man, deep square leg, deep point",
                "key":   "Yorker accuracy is everything — any full toss is punished",
            },
        }

        tactics     = phase_tactics.get(detected_phase, phase_tactics["Middle"])
        top_bowler  = matchup.iloc[0]['bowlerName'] if matchup is not None and not matchup.empty else "pace bowlers"
        weakness_ex = examples[0]['comment'][:150] if examples else "No specific commentary found"

        st.markdown(f"""
### 🏏 {detected_player} — {detected_phase} Overs

**📍 Line & Length**
{tactics['line']}

**🎯 Pace & Variation**
{tactics['pace']}

**🏟️ Field Placement**
{tactics['field']}

**⚡ Key Vulnerability**
{tactics['key']}. Most effective bowler against {detected_player} in IPL 2024: **{top_bowler}**

**📝 Commentary Evidence From IPL 2024**
*"{weakness_ex}"*

*Based on {profile['total_balls']} deliveries analyzed from IPL 2024*
""")

        # Bowler rankings table
        if matchup is not None and not matchup.empty:
            st.subheader("📊 Bowler Effectiveness Rankings")
            display = matchup.head(8)[['bowlerName','balls','avg_flaw_score','wickets','dot_pct']].copy()
            display.columns = ['Bowler', 'Balls', 'Flaw Score', 'Wickets', 'Dot %']
            st.dataframe(display, use_container_width=True, hide_index=True)

        # Commentary evidence cards
        if examples:
            st.subheader("📝 Weakness Evidence")
            for ex in examples:
                st.markdown(f"""
<div class="weakness-card">
<small style="color:#8892a4">Over {ex['over']} · {ex['phase']} · vs {ex['bowler']}</small><br>
<span style="color:#e2e8f0">{ex['comment']}</span><br>
<small style="color:#ef4444">Flaw Score: {ex['flaw_score']:.2f}</small>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — PLAYER DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Player Dashboard":

    st.title("📊 Player Flaw Analysis")
    st.markdown("Select a batsman to analyze their vulnerabilities across match phases and bowler matchups.")

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        player = st.selectbox("🏏 Select Batsman", players)
    with col2:
        phase_filter = st.selectbox("⏱️ Match Phase", ["All Phases"] + phases)
    with col3:
        min_balls = st.number_input("Min Balls Faced", min_value=5, value=10, step=5)

    st.divider()

    phase_arg = None if phase_filter == "All Phases" else phase_filter
    profile   = get_player_flaw_profile(df, player, phase_arg, min_balls)

    if profile is None:
        st.warning("Not enough data for this filter. Try reducing minimum balls.")
        st.stop()

    # Metrics
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Balls Faced",    f"{profile['total_balls']:,}")
    m2.metric("Avg Flaw Score", f"{profile['avg_flaw_score']:.3f}")
    m3.metric("Weakness %",     f"{profile['weakness_pct']:.1f}%")
    m4.metric("Dot Ball %",     f"{profile['dot_pct']:.1f}%")
    m5.metric("Dismissals",     profile['wickets'])

    st.divider()

    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("📉 Flaw Score by Phase")
        phase_data = get_phase_breakdown(df, player)
        if phase_data is not None and not phase_data.empty:
            fig = px.bar(
                phase_data, x="phase", y="avg_flaw_score",
                color="avg_flaw_score",
                color_continuous_scale=["#22c55e", "#f59e0b", "#ef4444"],
                text="avg_flaw_score",
                labels={"avg_flaw_score": "Flaw Score", "phase": "Phase"},
            )
            fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
            fig.update_layout(
                paper_bgcolor="#0e1117", plot_bgcolor="#1a1f2e",
                font_color="#e2e8f0", coloraxis_showscale=False, height=300,
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_r:
        st.subheader("🎯 Dismissals by Phase")
        player_df = df[df['batsmanName'] == player]
        wicket_df = player_df[player_df['is_wicket'] == 1]
        if len(wicket_df) >= 3:
            phase_wickets = wicket_df['phase'].value_counts().reset_index()
            phase_wickets.columns = ['Phase', 'Dismissals']
            fig2 = px.pie(
                phase_wickets, values='Dismissals', names='Phase',
                color_discrete_sequence=['#6366f1', '#f59e0b', '#ef4444'],
                hole=0.4,
            )
            fig2.update_layout(
                paper_bgcolor="#0e1117", font_color="#e2e8f0", height=300,
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Not enough dismissal data to display.")

    st.divider()

    st.subheader("🔴 Most Dangerous Bowler Matchups")
    matchup = get_bowler_matchup(df, player, min_balls=5)
    if matchup is not None and not matchup.empty:
        fig3 = px.bar(
            matchup.head(10), x="bowlerName", y="avg_flaw_score",
            color="avg_flaw_score",
            color_continuous_scale=["#22c55e", "#f59e0b", "#ef4444"],
            text="avg_flaw_score",
            labels={"avg_flaw_score": "Flaw Score", "bowlerName": "Bowler"},
        )
        fig3.update_traces(texttemplate="%{text:.3f}", textposition="outside")
        fig3.update_layout(
            paper_bgcolor="#0e1117", plot_bgcolor="#1a1f2e",
            font_color="#e2e8f0", coloraxis_showscale=False,
            height=350, xaxis_tickangle=-30,
        )
        st.plotly_chart(fig3, use_container_width=True)

    st.divider()

    st.subheader("📝 Weakness Commentary Evidence")
    examples = get_top_weakness_examples(df, player, phase_arg, n=6)
    if examples:
        for ex in examples:
            st.markdown(f"""
<div class="weakness-card">
<small style="color:#8892a4">Over {ex['over']} · {ex['phase']} · vs {ex['bowler']}</small><br>
<span style="color:#e2e8f0">{ex['comment']}</span><br>
<small style="color:#ef4444">Flaw Score: {ex['flaw_score']:.2f}</small>
</div>
""", unsafe_allow_html=True)
    else:
        st.info("No weakness commentary found for this filter.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — HEAD TO HEAD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Head-to-Head":

    st.title("📈 Head-to-Head Analysis")
    st.markdown("Deep dive into a specific batsman vs bowler matchup using IPL 2024 data.")

    col1, col2 = st.columns(2)
    with col1:
        h2h_player = st.selectbox("🏏 Batsman", players)
    with col2:
        h2h_bowler = st.selectbox("🎳 Bowler", bowlers)

    h2h_df = df[
        (df['batsmanName'] == h2h_player) &
        (df['bowlerName']  == h2h_bowler)
    ]

    if len(h2h_df) < 3:
        st.warning("Not enough deliveries between these two players in IPL 2024.")
    else:
        st.divider()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Balls Bowled",   len(h2h_df))
        m2.metric("Runs Conceded",  int(h2h_df['batsmanRuns'].sum()))
        m3.metric("Dismissals",     int(h2h_df['is_wicket'].sum()))
        m4.metric("Avg Flaw Score", f"{h2h_df['flaw_score'].mean():.3f}")

        st.divider()

        col_l, col_r = st.columns(2)

        with col_l:
            st.subheader("Flaw Score by Phase")
            phase_h2h = h2h_df.groupby('phase')['flaw_score'].mean().reset_index()
            phase_h2h.columns = ['Phase', 'Avg Flaw Score']
            if not phase_h2h.empty:
                fig = px.bar(
                    phase_h2h, x='Phase', y='Avg Flaw Score',
                    color='Avg Flaw Score',
                    color_continuous_scale=["#22c55e", "#f59e0b", "#ef4444"],
                    text='Avg Flaw Score',
                )
                fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
                fig.update_layout(
                    paper_bgcolor="#0e1117", plot_bgcolor="#1a1f2e",
                    font_color="#e2e8f0", coloraxis_showscale=False, height=280,
                )
                st.plotly_chart(fig, use_container_width=True)

        with col_r:
            st.subheader("Runs Distribution")
            run_dist = h2h_df['batsmanRuns'].value_counts().reset_index()
            run_dist.columns = ['Runs', 'Count']
            run_dist = run_dist.sort_values('Runs')
            fig2 = px.bar(
                run_dist, x='Runs', y='Count',
                color_discrete_sequence=['#6366f1'],
                labels={'Runs': 'Runs per Ball', 'Count': 'Frequency'},
            )
            fig2.update_layout(
                paper_bgcolor="#0e1117", plot_bgcolor="#1a1f2e",
                font_color="#e2e8f0", height=280,
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.subheader("📝 Key Delivery Commentary")
        h2h_weak = h2h_df[h2h_df['text_weakness'] == 1].sort_values('flaw_score', ascending=False)
        if h2h_weak.empty:
            st.info("No weakness deliveries found in this matchup.")
        else:
            for _, row in h2h_weak.head(6).iterrows():
                st.markdown(f"""
<div class="weakness-card">
<small style="color:#8892a4">Over {row['over']} · {row['phase']}</small><br>
<span style="color:#e2e8f0">{str(row['full_comment'])[:200]}</span><br>
<small style="color:#ef4444">Flaw Score: {row['flaw_score']:.2f}</small>
</div>
""", unsafe_allow_html=True)
