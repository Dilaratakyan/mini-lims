import streamlit as st
from datetime import date
from db import init_db, get_all_samples, add_sample, update_sample_status, delete_sample

st.set_page_config(page_title="Numune Takip", page_icon="📋", layout="wide")
init_db()

st.title("📋 Numune Takip Sistemi")
st.caption("Laboratuvar numunelerini kaydedin, durumlarını izleyin ve güncelleyin.")

tab1, tab2 = st.tabs(["Numune Listesi", "Yeni Numune Ekle"])

with tab1:
    df = get_all_samples()

    col1, col2 = st.columns(2)
    with col1:
        status_filter = st.multiselect(
            "Duruma göre filtrele",
            options=df["status"].unique().tolist() if not df.empty else [],
            default=df["status"].unique().tolist() if not df.empty else [],
        )
    with col2:
        search = st.text_input("Numune adına göre ara")

    filtered = df.copy()
    if not filtered.empty:
        if status_filter:
            filtered = filtered[filtered["status"].isin(status_filter)]
        if search:
            filtered = filtered[filtered["sample_name"].str.contains(search, case=False, na=False)]

    st.dataframe(filtered, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Numune Durumu Güncelle / Sil")
    if not df.empty:
        selected_id = st.selectbox(
            "Numune seç (ID)",
            options=df["id"].tolist(),
            format_func=lambda x: f"#{x} - {df[df['id'] == x]['sample_name'].values[0]}",
        )
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            new_status = st.selectbox("Yeni durum", ["Bekliyor", "İşlemde", "Tamamlandı", "İptal"])
        with c2:
            if st.button("Durumu Güncelle", use_container_width=True):
                update_sample_status(selected_id, new_status)
                st.success("Durum güncellendi.")
                st.rerun()
        with c3:
            if st.button("Numuneyi Sil", type="secondary", use_container_width=True):
                delete_sample(selected_id)
                st.warning("Numune silindi.")
                st.rerun()
    else:
        st.info("Henüz kayıtlı numune yok.")

with tab2:
    st.subheader("Yeni Numune Kaydı")
    with st.form("new_sample_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            sample_name = st.text_input("Numune Adı *", placeholder="örn. RNA-045")
            sample_type = st.selectbox("Numune Tipi", ["RNA", "gDNA", "Protein", "Plazmid", "Hücre Kültürü", "Diğer"])
            date_received = st.date_input("Alınma Tarihi", value=date.today())
        with c2:
            status = st.selectbox("Başlangıç Durumu", ["Bekliyor", "İşlemde", "Tamamlandı"])
            researcher = st.text_input("Sorumlu Araştırmacı", placeholder="örn. A. Yılmaz")
            notes = st.text_area("Notlar", placeholder="Ek bilgi, protokol, kaynak hücre hattı vb.")

        submitted = st.form_submit_button("Kaydet", use_container_width=True)
        if submitted:
            if not sample_name:
                st.error("Lütfen bir numune adı girin.")
            else:
                add_sample(sample_name, sample_type, date_received, status, researcher, notes)
                st.success(f"'{sample_name}' başarıyla kaydedildi.")
                st.rerun()
