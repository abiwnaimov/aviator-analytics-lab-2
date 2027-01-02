
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="MINES ANALYTICS LAB 2.0",
    page_icon="💣",
    layout="wide"
)

# SESSION STATE
defaults = {
    "board": None,
    "revealed": [],
    "game_over": True,
    "history": [],
    "status": "Start a demo round",
    "recorded": True
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def probability(mines, picks):
    result = 1.0
    for i in range(picks):
        result *= (25 - mines - i) / (25 - i)
    return result


def record_round(result, payout=0):
    if not st.session_state.recorded:
        st.session_state.history.append({
            "Round": len(st.session_state.history) + 1,
            "Result": result,
            "Opened": len(st.session_state.revealed),
            "Mines": mines,
            "Bet": bet,
            "Payout": round(payout, 2)
        })
        st.session_state.recorded = True


def start_round():
    board = np.zeros(25, dtype=int)
    positions = np.random.choice(
        25, mines, replace=False
    )
    board[positions] = 1

    st.session_state.board = board
    st.session_state.revealed = []
    st.session_state.game_over = False
    st.session_state.recorded = False
    st.session_state.status = "Round started!"
    

def open_cell(i):
    if st.session_state.game_over:
        return

    if i in st.session_state.revealed:
        return

    if st.session_state.board[i] == 1:
        st.session_state.game_over = True
        st.session_state.status = "💥 Mine! Round lost."
        record_round("Loss")
    else:
        st.session_state.revealed.append(i)
        st.session_state.status = "💎 Safe cell!"

        if len(st.session_state.revealed) == 25 - mines:
            st.session_state.game_over = True
            st.session_state.status = "🏆 All safe cells opened!"
            p = probability(mines, len(st.session_state.revealed))
            record_round("Win", bet / p if p else 0)


def cash_out():
    if st.session_state.revealed:
        p = probability(
            mines, len(st.session_state.revealed)
        )
        payout = bet / p if p else 0
        st.session_state.game_over = True
        st.session_state.status = "💰 Demo cash-out completed!"
        record_round("Cash out", payout)


# HEADER
st.title("💣 MINES ANALYTICS LAB 2.0")
st.caption("Probability • Statistics • Demo Simulator")

st.warning(
    "Educational mathematical simulator only. "
    "It cannot detect hidden mines or predict casino outcomes."
)

# SETTINGS
st.sidebar.header("⚙️ Game settings")

mines = st.sidebar.slider(
    "Number of mines", 1, 24, 5
)

bet = st.sidebar.number_input(
    "Demo bet amount", min_value=1.0, value=10.0
)

# PROBABILITY
st.header("📊 Probability analysis")

opened = len(st.session_state.revealed)

p_all = probability(mines, opened)

next_safe = (
    (25 - mines - opened) / (25 - opened)
    if opened < 25 else 0
)

c1, c2, c3 = st.columns(3)

c1.metric("Total cells", 25)
c2.metric("Mines", mines)
c3.metric("Safe cells", 25 - mines)

c1, c2, c3 = st.columns(3)

c1.metric(
    "All opened cells safe",
    f"{p_all * 100:.2f}%"
)

c2.metric(
    "Next cell safe",
    f"{next_safe * 100:.2f}%"
)

c3.metric(
    "Next cell mine",
    f"{(1-next_safe) * 100:.2f}%"
)

st.divider()

# BOARD
st.header("🎮 Interactive MINES board")

st.write(st.session_state.status)

if st.button(
    "🚀 Start new demo round",
    use_container_width=True
):
    start_round()

if st.session_state.board is not None:

    for row in range(5):
        cols = st.columns(5)

        for col in range(5):
            i = row * 5 + col

            if i in st.session_state.revealed:
                label = "💎"
            elif (
                st.session_state.game_over
                and st.session_state.board[i] == 1
            ):
                label = "💣"
            else:
                label = "⬜"

            cols[col].button(
                label,
                key=f"cell_{i}",
                use_container_width=True,
                disabled=(
                    st.session_state.game_over
                    or i in st.session_state.revealed
                ),
                on_click=open_cell,
                args=(i,)
            )

    if not st.session_state.game_over:
        st.button(
            "💰 Cash out (demo)",
            use_container_width=True,
            on_click=cash_out
        )

st.caption(
    "The board is randomly generated for demonstration. "
    "It is not connected to any real casino game."
)

st.divider()

# MULTIPLIER
st.header("💰 Theoretical payout analysis")

fair_multiplier = 1 / p_all if p_all > 0 else 0

st.metric(
    "Theoretical fair multiplier",
    f"{fair_multiplier:.2f}x"
)

st.metric(
    "Theoretical fair payout",
    f"{bet * fair_multiplier:.2f}"
)

st.caption(
    "This is a mathematical fair-odds calculation, "
    "not a real casino payout or guaranteed profit."
)

st.divider()

# CHART
st.header("📈 Probability chart")

data = []

for i in range(26 - mines):
    data.append({
        "Opened cells": i,
        "Probability (%)": probability(mines, i) * 100
    })

df = pd.DataFrame(data)

fig = px.line(
    df,
    x="Opened cells",
    y="Probability (%)",
    markers=True,
    title="Probability that all selected cells are safe"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# HISTORY
st.header("📜 Round history")

if st.session_state.history:
    history = pd.DataFrame(st.session_state.history)
    st.dataframe(history, use_container_width=True)

    st.metric("Total rounds", len(history))
    st.metric(
        "Wins",
        int(history["Result"].isin(["Win", "Cash out"]).sum())
    )
    st.metric(
        "Losses",
        int((history["Result"] == "Loss").sum())
    )

else:
    st.info("No rounds recorded yet.")

if st.button("🗑️ Clear history"):
    st.session_state.history = []
    st.rerun()

st.divider()

st.info(
    "Past rounds cannot reveal future mine locations. "
    "Every demo board is independently randomized."
)
