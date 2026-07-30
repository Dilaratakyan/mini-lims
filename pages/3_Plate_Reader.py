import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Plate Reader Analizi", page_icon="📊", layout="wide")

st.title("📊 Plate Reader Analiz Aracı")
st.caption("Standart eğri (kalibrasyon) kullanarak bilinmeyen numune konsantrasyonlarını hesaplayın (ör. ELISA, Bradford, BCA).")

with st.expander("📄 Beklenen CSV formatı ve örnek veri", expanded=False):
    st.markdown(
        """
        CSV dosyanız şu sütunları içermelidir:

        | Well | Type | Concentration | Absorbance |
        |---|---|---|---|
        | A1 | Standard | 0 | 0.045 |
        | A2 | Standard | 12.5 | 0.210 |
        | B1 | Unknown |  | 0.315 |

        - **Type**: `Standard` veya `Unknown`
        - **Concentration**: Sadece standartlar için bilinen konsantrasyon (birim: µg/mL, ng/mL vb. — kendi biriminizi kullanın)
        - **Absorbance**: Ölçülen absorbans değeri
        """
    )
    sample_path = os.path.join(os.path.dirname(__file__), "..", "sample_data", "plate_reader_example.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button("Örnek CSV dosyasını indir", f, file_name="plate_reader_example.csv", use_container_width=True)

uploaded = st.file_uploader("Plate reader verinizi (CSV) yükleyin", type=["csv"])
use_example = st.checkbox("Örnek veriyle dene", value=uploaded is None)

df = None
if uploaded is not None:
    df = pd.read_csv(uploaded)
elif use_example:
    sample_path = os.path.join(os.path.dirname(__file__), "..", "sample_data", "plate_reader_example.csv")
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)

if df is not None:
    required_cols = {"Well", "Type", "Concentration", "Absorbance"}
    if not required_cols.issubset(df.columns):
        st.error(f"CSV dosyasında şu sütunlar eksik: {required_cols - set(df.columns)}")
    else:
        st.subheader("Ham Veri")
        st.dataframe(df, use_container_width=True, hide_index=True)

        standards = df[df["Type"] == "Standard"].dropna(subset=["Concentration", "Absorbance"])
        unknowns = df[df["Type"] == "Unknown"].copy()

        if len(standards) < 2:
            st.error("Standart eğri çizmek için en az 2 standart numune gerekir.")
        else:
            x = standards["Concentration"].astype(float).values
            y = standards["Absorbance"].astype(float).values

            # Basit doğrusal regresyon: Absorbans = m * Konsantrasyon + b
            m, b = np.polyfit(x, y, 1)
            y_pred = m * x + b
            ss_res = np.sum((y - y_pred) ** 2)
            ss_tot = np.sum((y - np.mean(y)) ** 2)
            r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 1.0

            st.subheader("Standart Eğri")
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x, y=y, mode="markers", name="Standartlar", marker=dict(size=10)))
            x_line = np.linspace(min(x), max(x), 100)
            fig.add_trace(go.Scatter(x=x_line, y=m * x_line + b, mode="lines", name="Doğrusal Uyum (Fit)"))
            fig.update_layout(
                xaxis_title="Konsantrasyon",
                yaxis_title="Absorbans",
                title=f"Standart Eğri: Absorbans = {m:.4f} × Konsantrasyon + {b:.4f}  (R² = {r_squared:.4f})",
            )
            st.plotly_chart(fig, use_container_width=True)

            if r_squared < 0.98:
                st.warning(f"R² değeri ({r_squared:.4f}) 0.98'in altında — standart eğrinizin kalitesini kontrol etmenizi öneririz.")
            else:
                st.success(f"Standart eğri kalitesi iyi (R² = {r_squared:.4f}).")

            if not unknowns.empty:
                unknowns["Calculated_Concentration"] = (unknowns["Absorbance"] - b) / m
                st.subheader("Bilinmeyen Numunelerin Hesaplanan Konsantrasyonları")
                st.dataframe(
                    unknowns[["Well", "Absorbance", "Calculated_Concentration"]].round(4),
                    use_container_width=True,
                    hide_index=True,
                )
                csv_out = unknowns.to_csv(index=False).encode("utf-8")
                st.download_button("Sonuçları CSV olarak indir", csv_out, file_name="plate_reader_sonuclari.csv")
            else:
                st.info("Veri setinde 'Unknown' tipinde numune bulunamadı.")
else:
    st.info("Başlamak için bir CSV dosyası yükleyin ya da örnek veriyi kullanın.")
