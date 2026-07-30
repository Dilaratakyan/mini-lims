# 🧬 Mini-LIMS — Moleküler Biyoloji Laboratuvarı için Hafif Veri Yönetim Sistemi

Moleküler biyoloji laboratuvarlarının günlük ihtiyaç duyduğu üç işlevi tek bir web
uygulamasında birleştiren, Python/Streamlit ile geliştirilmiş açık kaynaklı bir araç:

- **📋 Numune Takip** — Numuneleri kaydedin, durumlarını (bekliyor / işlemde / tamamlandı)
  güncelleyin, filtreleyin ve arayın. Veriler SQLite veritabanında kalıcı olarak saklanır.
- **🧪 qPCR Analizi** — Ham Ct değerlerinden **ΔΔCt (Livak) yöntemiyle** gen ekspresyonundaki
  kat-değişimi (fold-change) otomatik olarak hesaplar ve görselleştirir.
- **📊 Plate Reader Analizi** — Standart eğri (kalibrasyon eğrisi) oluşturarak ELISA, Bradford,
  BCA gibi deneylerden elde edilen bilinmeyen numune konsantrasyonlarını hesaplar
  (R² kalite kontrolü dahil).

## 🎯 Projenin Amacı

Bu proje, ıslak laboratuvar deneyimi ile hesaplamalı/veri analizi becerilerini
birleştirmeyi amaçlayan bir portföy çalışmasıdır. Gerçek laboratuvar iş akışlarını
(numune takibi, qPCR analizi, kolorimetrik tayinler) temel alarak tasarlanmıştır.

## 🖥️ Ekran Görüntüleri

*(Buraya uygulamayı çalıştırdıktan sonra aldığınız ekran görüntülerini ekleyin —
işverenler kodu çalıştırmadan önce görsel bir önizleme görmeyi tercih eder.)*

## 🚀 Kurulum ve Çalıştırma

```bash
# Depoyu klonlayın
git clone https://github.com/KULLANICI_ADINIZ/mini-lims.git
cd mini-lims

# Gerekli kütüphaneleri kurun
pip install -r requirements.txt

# Uygulamayı başlatın
streamlit run app.py
```

Uygulama varsayılan olarak `http://localhost:8501` adresinde açılır.

## 📂 Proje Yapısı

```
mini-lims/
├── app.py                      # Ana sayfa (özet gösterge paneli)
├── db.py                       # SQLite veritabanı yardımcı fonksiyonları
├── pages/
│   ├── 1_Numune_Takip.py       # Numune kayıt ve takip modülü
│   ├── 2_qPCR_Analizi.py       # ΔΔCt analiz modülü
│   └── 3_Plate_Reader.py       # Standart eğri / konsantrasyon hesaplama modülü
├── sample_data/
│   ├── qpcr_example.csv        # Örnek qPCR veri seti
│   └── plate_reader_example.csv# Örnek plate reader veri seti
└── requirements.txt
```

## 🧪 Kullanılan Yöntemler

- **ΔΔCt yöntemi**: Livak & Schmittgen (2001) tarafından tanımlanan, qPCR verilerinden
  göreceli gen ekspresyonu hesaplamak için standart yöntem.
- **Doğrusal regresyon ile standart eğri**: Bilinen konsantrasyonlardaki absorbans
  değerlerinden en küçük kareler yöntemiyle kalibrasyon eğrisi (y = mx + b) oluşturma.

## 🛠️ Kullanılan Teknolojiler

Python · Streamlit · pandas · NumPy · Plotly · SQLite

## 📌 Notlar

Bu araç eğitim ve portföy amaçlı geliştirilmiştir; klinik veya düzenleyici kararlar
için kullanılmadan önce kurumunuzun doğrulama prosedürlerinden geçirilmelidir.

## 📄 Lisans

MIT License — serbestçe kullanabilir, değiştirebilir ve dağıtabilirsiniz.
