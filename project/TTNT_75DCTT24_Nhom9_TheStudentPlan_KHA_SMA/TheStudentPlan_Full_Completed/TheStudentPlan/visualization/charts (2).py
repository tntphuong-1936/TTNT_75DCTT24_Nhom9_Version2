"""Các biểu đồ kết quả tối ưu."""
import pandas as pd
import streamlit as st


def show_convergence(kha_result, sma_result):
    max_len = max(len(kha_result["history"]), len(sma_result["history"]))
    frame = pd.DataFrame({
        "Vòng lặp": range(1, max_len + 1),
        "KHA": kha_result["history"] + [None] * (max_len - len(kha_result["history"])),
        "SMA": sma_result["history"] + [None] * (max_len - len(sma_result["history"])),
    }).set_index("Vòng lặp")
    st.line_chart(frame, use_container_width=True)


def show_comparison(summary):
    rows = []
    for algorithm, metrics in summary.items():
        rows.append({"Thuật toán": algorithm, **metrics})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
