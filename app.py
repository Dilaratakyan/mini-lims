import streamlit as st
from db import init_db, get_all_samples

st.set_page_config(
    page_title="Mini-LIMS | Laboratuvar Yönetim Sistemi",
    page_icon="🧬",
    layout="wide",
)

init_db()

st.title("🧬 Mini-LIMS")
st.subheader("Moleküler Biyoloji Laboratuvarı için Hafif Veri Yönetim Sistemi")

st.markdown(
    """
    Bu uygulama, bir moleküler biyoloji laboratuvarının günlük ihtiyaçlarını
    karşılamak üzere tasarlanmış üç modülden oluşur:

    - **📋 Numune Takip** — Örneklerin kaydını tutun, durumlarını güncelleyin
    - **🧪 qPCR Analizi** — Ct değerlerinden ΔΔCt yöntemiyle kat-değişim (fold-change) hesaplayın
    - **📊 Plate Reader Analizi** — Standart eğri ile bilinmeyen numune konsantrasyonlarını hesaplayın

    Soldaki menüden bir modül seçerek başlayın.
    """
)

st.divider()

col1, col2, col3 = st.columns(3)
df = get_all_samples()

with col1:
    st.metric("Toplam Numune", len(df))
with col2:
    aktif = len(df[df["status"] != "Tamamlandı"]) if not df.empty else 0
    st.metric("İşlemdeki Numune", aktif)
with col3:
    tamamlanan = len(df[df["status"] == "Tamamlandı"]) if not df.empty else 0
    st.metric("Tamamlanan Numune", tamamlanan)

st.divider()
st.caption("Son eklenen numuneler")
st.dataframe(df.head(5), use_container_width=True, hide_index=True)
