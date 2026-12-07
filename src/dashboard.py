from pathlib import Path

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Autonomous Robot Dashboard", layout="wide")
st.title("Autonomous Robot - 2D Dashboard")
st.caption("Educational simulation only; not a real-robot safety monitor.")

path = st.sidebar.text_input("CSV telemetry file", "outputs/simulation.csv")

if not Path(path).exists():
    st.info("Run the simulation first: python src/run_simulation.py")
else:
    df = pd.read_csv(path)

    a, b, c, d = st.columns(4)
    a.metric("Frames", len(df))
    b.metric(
        "Line detection",
        f"{100 * df.line_found.astype(bool).mean():.1f}%"
    )
    valid = df.error.dropna()
    c.metric(
        "Mean absolute error",
        f"{valid.abs().mean():.3f}" if len(valid) else "N/A"
    )
    obstacle_count = int(df.obstacle_detected.astype(bool).sum())
    d.metric("Obstacle frames", obstacle_count)

    st.subheader("2D Robot trajectory")

    if {"robot_x", "robot_y"}.issubset(df.columns):
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(df.robot_x, df.robot_y, label="Robot trajectory")
        ax.scatter(
            df.robot_x.iloc[0], df.robot_y.iloc[0],
            marker="o", s=90, label="Start"
        )
        ax.scatter(
            df.robot_x.iloc[-1], df.robot_y.iloc[-1],
            marker="X", s=110, label="Current position"
        )
        ax.set_xlabel("X position")
        ax.set_ylabel("Y position")
        ax.set_title("Simulated robot path")
        ax.grid(True)
        ax.axis("equal")
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)

        st.metric(
            "Final X position",
            f"{df.robot_x.iloc[-1]:.3f}"
        )
        st.metric(
            "Final Y position",
            f"{df.robot_y.iloc[-1]:.3f}"
        )
    else:
        st.warning("Run the updated simulation to generate robot coordinates.")

    st.subheader("Tracking error")
    st.line_chart(df.set_index("time_s")[["error"]])

    st.subheader("Steering and wheel commands")
    st.line_chart(
        df.set_index("time_s")[["steering", "left_speed", "right_speed"]]
    )

    st.subheader("Obstacle avoidance response")
    st.line_chart(df.set_index("time_s")[["avoidance_bias"]])
    st.bar_chart(df["avoidance_state"].value_counts())

    st.subheader("Latest telemetry")
    st.dataframe(df.tail(25), use_container_width=True)

    st.download_button(
        "Download telemetry CSV",
        df.to_csv(index=False),
        file_name="robot_telemetry.csv",
        mime="text/csv"
    )
