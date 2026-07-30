import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

st.set_page_config(page_title="qPCR Analizi", page_icon="🧪", layout="wide")

st.title("🧪 qPCR Analiz Aracı")
st.caption("ΔΔCt (Livak) yöntemiyle gen ekspresyon kat-değişimi (fold-change) hesaplayın.")

with st.expander("📄 Beklenen CSV formatı ve örnek veri", expanded=False):
    st.markdown(
        """
        CSV dosyanız şu sütunları içermelidir:

        | Sample | Group | Gene | Ct |
        |---|---|---|---|
        | S1 | Control | GAPDH | 18.2 |
        | S1 | Control | GeneX | 24.5 |
        | S2 | Treatment | GAPDH | 18.4 |
        | S2 | Treatment | GeneX | 21.1 |

        - **Sample**: Numune/replikasyon adı
        - **Group**: Kontrol veya deney grubu
        - **Gene**: Referans (housekeeping) gen veya hedef gen adı
        - **Ct**: Cycle threshold (döngü eşik) değeri
        """
    )
    sample_path = os.path.join(os.path.dirname(__file__), "..", "sample_data", "qpcr_example.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button("Örnek CSV dosyasını indir", f, file_name="qpcr_example.csv", use_container_width=True)

uploaded = st.file_uploader("qPCR verinizi (CSV) yükleyin", type=["csv"])

use_example = st.checkbox("Örnek veriyle dene", value=uploaded is None)

df = None
if uploaded is not None:
    df = pd.read_csv(uploaded)
elif use_example:
    sample_path = os.path.join(os.path.dirname(__file__), "..", "sample_data", "qpcr_example.csv")
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)

if df is not None:
    required_cols = {"Sample", "Group", "Gene", "Ct"}
    if not required_cols.issubset(df.columns):
        st.error(f"CSV dosyasında şu sütunlar eksik: {required_cols - set(df.columns)}")
    else:
        st.subheader("Ham Veri")
        st.dataframe(df, use_container_width=True, hide_index=True)

        genes = sorted(df["Gene"].unique().tolist())
        groups = sorted(df["Group"].unique().tolist())

        c1, c2, c3 = st.columns(3)
        with c1:
            reference_gene = st.selectbox("Referans (housekeeping) gen", genes, index=0)
        with c2:
            target_genes = st.multiselect("Hedef gen(ler)", [g for g in genes if g != reference_gene],
                                           default=[g for g in genes if g != reference_gene])
        with c3:
            control_group = st.selectbox("Kontrol grubu", groups, index=0)

        if target_genes:
            # Pivot: her Sample için Gene -> Ct
            pivot = df.pivot_table(index=["Sample", "Group"], columns="Gene", values="Ct").reset_index()

            results = []
            for target in target_genes:
                if target not in pivot.columns or reference_gene not in pivot.columns:
                    continue
                temp = pivot[["Sample", "Group", reference_gene, target]].copy()
                temp["dCt"] = temp[target] - temp[reference_gene]
                control_mean_dct = temp.loc[temp["Group"] == control_group, "dCt"].mean()
                temp["ddCt"] = temp["dCt"] - control_mean_dct
                temp["Fold_Change"] = 2 ** (-temp["ddCt"])
                temp["Gene"] = target
                results.append(temp)

            if results:
                result_df = pd.concat(results, ignore_index=True)

                st.subheader("Sonuçlar")
                display_cols = ["Sample", "Group", "Gene", reference_gene, "dCt", "ddCt", "Fold_Change"]
                display_cols = [c for c in display_cols if c in result_df.columns]
                st.dataframe(
                    result_df[display_cols].rename(columns={reference_gene: f"Ct_{reference_gene}"}).round(3),
                    use_container_width=True,
                    hide_index=True,
                )

                st.subheader("Kat-Değişim (Fold Change) Grafiği")
                summary = result_df.groupby(["Group", "Gene"])["Fold_Change"].mean().reset_index()
                fig = px.bar(
                    summary,
                    x="Gene",
                    y="Fold_Change",
                    color="Group",
                    barmode="group",
                    title="Gruplara Göre Ortalama Kat-Değişim (2^-ΔΔCt)",
                )
                fig.add_hline(y=1, line_dash="dash", line_color="gray", annotation_text="Kontrol seviyesi (=1)")
                st.plotly_chart(fig, use_container_width=True)

                csv_out = result_df.to_csv(index=False).encode("utf-8")
                st.download_button("Sonuçları CSV olarak indir", csv_out, file_name="qpcr_sonuclari.csv")
        else:
            st.warning("Lütfen en az bir hedef gen seçin.")
else:
    st.info("Başlamak için bir CSV dosyası yükleyin ya da örnek veriyi kullanın.")
