import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import math

st.set_page_config(
    page_title="MINES ANALYTICS LAB 1.0",
    page_icon="💣",
    layout="wide"
)

st.title("💣 MINES ANALYTICS LAB 1.0")
st.caption("Mines game — probability and statistical analysis")

st.warning(
    "This application calculates mathematical probabilities. "
    "It cannot predict hidden mines or guarantee safe cells."
)

st.sidebar.header("Game settings")

mines = st.sidebar.slider(
    "Number of mines", 1, 24, 5
)

bet = st.sidebar.number_input(
    "Bet amount", min_value=1.0, value=10.0
)

opened = st.sidebar.slider(
    "Number of selected cells", 0, 25-mines, 3
)

st.subheader("📊 Probability analysis")

safe_probability = 1.0

for i in range(opened):
    safe_probability *= (25-mines-i)/(25-i)

mine_probability = 1-safe_probability

col1, col2, col3 = st.columns(3)

col1.metric("Total cells", "25")
col2.metric("Mines", mines)
col3.metric("Safe cells", 25-mines)

col1, col2 = st.columns(2)

col1.metric(
    "Probability all selected cells are safe",
    f"{safe_probability*100:.2f}%"
)

col2.metric(
    "Probability of hitting a mine",
    f"{mine_probability*100:.2f}%"
)

st.divider()

st.subheader("🎮 MINES board simulator")

if "board" not in st.session_state:
    st.session_state.board = None

if st.button("Generate demo board"):
    board = np.zeros(25, dtype=int)
    positions = np.random.choice(25, mines, replace=False)
    board[positions] = 1
    st.session_state.board = board

if st.session_state.board is not None:
    board = st.session_state.board

    cols = st.columns(5)

    for i in range(25):
        with cols[i % 5]:
            if board[i] == 1:
                st.button(
                    "💣",
                    key=f"mine_{i}",
                    disabled=True
                )
            else:
                st.button(
                    "💎",
                    key=f"safe_{i}",
                    disabled=True
                )

    st.caption(
        "Demo board only. This is a random simulation, "
        "not the actual casino game."
    )
else:
    st.info("Press Generate demo board to create a sample.")

st.divider()

st.subheader("📈 Probability by number of selections")

data = []

for count in range(0, 25-mines+1):
    probability = 1.0

    for i in range(count):
        probability *= (25-mines-i)/(25-i)

    data.append({
        "Selected cells": count,
        "All safe (%)": probability*100
    })

df = pd.DataFrame(data)

fig = px.line(
    df,
    x="Selected cells",
    y="All safe (%)",
    markers=True,
    title="Probability of selecting only safe cells"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("📋 Probability table")

st.dataframe(
    df.style.format({"All safe (%)": "{:.2f}%"}),
    use_container_width=True
)

st.divider()

st.subheader("ℹ️ Important")

st.write(
    "Every new game has its own random outcome. "
    "Past results cannot reveal the location of future mines. "
    "The calculations assume a uniformly random board "
    "with the selected number of mines."
)


