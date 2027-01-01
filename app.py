
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import numpy as np
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

st.set_page_config(
    page_title="Aviator Analytics Lab 2.0",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ AVIATOR ANALYTICS LAB 2.0")
st.caption("Historical statistics and crash-game strategy simulator")

st.warning(
    "This application analyzes historical data. "
    "It cannot predict the next multiplier or guarantee profits."
)

st.sidebar.header("Settings")
target = st.sidebar.number_input(
    "Cash-out target",
    min_value=1.01,
    max_value=100.0,
    value=2.0,
    step=0.1
)

uploaded = st.file_uploader(
    "Upload Aviator history (CSV)",
    type=["csv"]
)

if uploaded:
    df = pd.read_csv(uploaded)
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        st.error("CSV must contain a numeric multiplier column.")
        st.stop()
    values = numeric.iloc[:, 0].dropna().to_numpy()
else:
    st.info("Demo mode: using sample historical data.")
    rng = np.random.default_rng(42)
    values = np.round(
        np.maximum(1, rng.lognormal(0.25, 0.8, 300)),
        2
    )

values = values[np.isfinite(values)]
values = values[values >= 1.0]

if len(values) == 0:
    st.error("No valid multipliers found.")
    st.stop()

data = pd.DataFrame({
    "Round": np.arange(1, len(values) + 1),
    "Multiplier": values
})

st.subheader("📊 Main statistics")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total rounds", len(values))
c2.metric("Average", f"{np.mean(values):.2f}x")
c3.metric("Median", f"{np.median(values):.2f}x")
c4.metric("Maximum", f"{np.max(values):.2f}x")

st.divider()

st.subheader("📈 Multiplier history")

fig = px.line(
    data,
    x="Round",
    y="Multiplier",
    title="Historical multiplier chart"
)
fig.update_yaxes(type="log")
fig.update_traces(
    mode="lines+markers",
    marker=dict(size=4)
)
st.plotly_chart(fig, width="stretch")

st.subheader("📉 Multiplier distribution")

hist = px.histogram(
    data,
    x="Multiplier",
    nbins=30,
    title="Distribution of recorded multipliers"
)
st.plotly_chart(hist, width="stretch")

st.subheader("🎯 Cash-out strategy simulator")

stake = st.number_input(
    "Bet amount",
    min_value=1.0,
    value=10.0
)

wins = values >= target
win_count = int(wins.sum())
loss_count = len(values) - win_count

profit = (
    win_count * stake * (target - 1)
    - loss_count * stake
)

col1, col2, col3 = st.columns(3)

col1.metric("Successful rounds", win_count)
col2.metric("Failed rounds", loss_count)
col3.metric("Hypothetical profit", f"{profit:.2f}")

st.caption(
    "Simulation uses recorded rounds and assumes a fixed stake "
    "and automatic cash-out target. Fees and other game rules "
    "are not included."
)

st.subheader("📋 Recent rounds")
st.dataframe(
    data.tail(20).iloc[::-1],
    width="stretch"
)

st.subheader("⚠️ Important")
st.write(
    "Each game round is independent. Historical results "
    "do not determine future outcomes. This dashboard is "
    "for statistical analysis, not betting predictions."

st.divider()

st.header("📊 Historical probability analysis")

thresholds = [1.5, 2.0, 3.0, 5.0, 10.0]

probability_data = []

for threshold in thresholds:
    count = int(np.sum(values >= threshold))
    probability = count / len(values) * 100

    probability_data.append({
        "Multiplier": f"{threshold}x or higher",
        "Rounds": count,
        "Historical frequency": f"{probability:.2f}%"
    })

st.dataframe(
    pd.DataFrame(probability_data),
    width="stretch"
)

st.caption(
    "These are historical frequencies, not guaranteed probabilities "
    "for the next round."
)

st.divider()

st.header("🤖 Experimental AI analysis")

st.warning(
    "The AI model is experimental. Crash-game rounds may be independent. "
    "This analysis cannot reliably predict the next multiplier."
)

if len(values) >= 60:

    categories = ["1.00–1.49x", "1.50–1.99x",
                  "2.00–2.99x", "3.00–4.99x", "5.00x+"]

    y_all = pd.cut(
        values,
        bins=[0, 1.5, 2, 3, 5, np.inf],
        labels=categories,
        right=False
    ).astype(str)

    X_all = np.array([
        np.log1p(np.minimum(values[i-10:i], 20))
        for i in range(10, len(values))
    ])

    y = y_all[10:]

    split = int(len(X_all) * 0.7)

    X_train = X_all[:split]
    X_test = X_all[split:]
    y_train = y[:split]
    y_test = y[split:]

    if len(set(y_train)) >= 2 and len(X_test) > 0:

        model = RandomForestClassifier(
            n_estimators=200,
            max_depth=5,
            random_state=42,
            class_weight="balanced"
        )

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        accuracy = accuracy_score(y_test, predictions)

        baseline = pd.Series(y_train).value_counts(
            normalize=True
        ).iloc[0]

        st.subheader("Historical model test")

        st.metric(
            "AI test accuracy",
            f"{accuracy * 100:.1f}%"
        )

        st.metric(
            "Simple baseline accuracy",
            f"{baseline * 100:.1f}%"
        )

        st.caption(
            "Test accuracy measures past classification performance. "
            "It does not establish an ability to predict future rounds."
        )

        latest = np.log1p(
            np.minimum(values[-10:], 20)
        ).reshape(1, -1)

        probabilities = model.predict_proba(latest)[0]

        results = pd.DataFrame({
            "Multiplier category": model.classes_,
            "Experimental model score": [
                f"{p * 100:.1f}%" for p in probabilities
            ]
        })

        st.subheader("Experimental category estimates")

        st.dataframe(results, width="stretch")

        st.info(
            "These scores are model outputs, not reliable odds "
            "or betting recommendations."
        )

    else:
        st.info(
            "There are not enough different result categories "
            "to train the model yet."
        )

else:
    st.info(
        "Upload at least 60 historical rounds to activate AI analysis."
    )

