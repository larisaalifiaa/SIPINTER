# 🎓 SIPINTER — Sistem Prediksi Indikator Tingkat Efisiensi Belajar Mahasiswa FTI Unand

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-19.0-61DAFB?logo=react&logoColor=black)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Logistic_Regression-F7931E?logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

Aplikasi web berbasis **Machine Learning (Logistic Regression)** untuk memprediksi tingkat efisiensi belajar mahasiswa **Fakultas Teknologi Informasi (FTI) Universitas Andalas** berdasarkan pola, intensitas, dan sikap penggunaan *Artificial Intelligence (AI) Tools* dalam perkuliahan, dilengkapi dengan **sistem rekomendasi/saran belajar personal**.

---

## 👥 Tim Pengembang (Kelompok 6 — Machine Learning)

| Nama Mahasiswa | NIM | Program Studi |
| :--- | :---: | :--- |
| **Hana Rahmadini** | `2411523010` | Sistem Informasi — FTI Universitas Andalas |
| **Nadila Lailany Numai** | `2411523025` | Sistem Informasi — FTI Universitas Andalas |
| **Larisa Alifia Handini** | `2411523026` | Sistem Informasi — FTI Universitas Andalas |

---

## ✨ Fitur Utama Sistem

1. **Prediksi Tingkat Efisiensi Belajar (Binary Classification):**
   Mengklasifikasikan pola belajar mahasiswa ke dalam kategori **Efisiensi Belajar Tinggi** atau **Efisiensi Belajar Rendah** beserta skor peluang probabilitas Sigmoid ($0\% - 100\%$).
2. **Identifikasi Tipe / Persona Belajar Mahasiswa:**
   Mengelompokkan gaya belajar pengguna (seperti *Smart & Strategic AI Learner*, *Effective AI Adopter*, *Fast Achiever (Waspada Ketergantungan)*, atau *Passive AI User*).
3. **Rekomendasi & Saran Belajar Personal:**
   Memberikan evaluasi kekuatan (*strengths*) dan langkah perbaikan spesifik berdasarkan 16 indikator profil akademik, intensitas pemakaian AI, gaya *prompting*, serta sikap kritis/kemandirian belajar.
4. **Analisis Faktor Dominan & Transparansi Model:**
   Menampilkan 5 faktor yang paling mendorong atau menghambat efisiensi belajar pengguna, serta tabel rincian matematis **Logistic Regression** (Koefisien $\beta$, *Odds Ratio*, nilai terstandarisasi $x$, dan skor linear $z$) untuk keperluan evaluasi akademis.

---

## 🧠 Metodologi & Performa Model Machine Learning

- **Sumber Data:** Kuesioner Penggunaan AI Tools Mahasiswa FTI Universitas Andalas (**168 responden bersih**, reliabilitas instrumen *Cronbach's Alpha* $\alpha = 0.881$).
- **Variabel Target ($Y$):** Rata-rata skor 7 indikator efisiensi belajar (`Q17`–`Q23`), dikategorikan menjadi:
  - `1` = **Efisiensi Belajar Tinggi** (rata-rata skor $\ge 4.0$ — 92 responden)
  - `0` = **Efisiensi Belajar Rendah** (rata-rata skor $< 4.0$ — 76 responden)
- **Atribut Input ($X$):** 16 atribut kuesioner (4 profil akademik, 6 pola & intensitas penggunaan AI, dan 6 indikator sikap/kebiasaan belajar `Q11`–`Q16`).
- **Pipeline Preprocessing:**
  - `OrdinalEncoder`: Mengubah fitur kategorikal bertingkat (*Semester, IPK, Frekuensi, Durasi, Lama Penggunaan*).
  - `OneHotEncoder(drop='first')`: Mengubah fitur kategorikal nominal (*Jenis Kelamin, Program Studi, Gaya Prompt*).
  - `StandardScaler`: Menstandarisasi seluruh fitur ke skala *Z-score* ($\mu = 0, \sigma = 1$).
- **Algoritma & Hyperparameter Tuning:**
  - **Binary Logistic Regression** dengan regulasi **L1 (Lasso)** (`penalty='l1'`, `C=0.5`, `solver='saga'`), diperoleh melalui **GridSearchCV 5-Fold Stratified Cross-Validation**.

### Perbandingan Hasil Evaluasi Data Training (80%) vs Testing (20%)

| Metrik Evaluasi | Data Training (134 Responden) | Data Testing (34 Responden) | 5-Fold CV (Training) | Selisih (*Gap*) |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | **76,87%** | **73,53%** | **71,70%** | `3,34%` *(Good Fit)* |
| **Precision** | **77,63%** | **77,78%** | — | `-0,15%` |
| **Recall** | **80,82%** | **73,68%** | — | `7,14%` |
| **F1-Score** | **79,19%** | **75,68%** | **74,60%** | `3,51%` |

---

## 📂 Struktur Folder Proyek

```text
Sistem-Prediksi-Efisiensi-Belajar/
├── backend/
│   ├── app.py                              # REST API Server (Flask) & Mesin Rekomendasi Personal
│   ├── model_efisiensi_belajar.joblib      # Model Pipeline Logistic Regression yang telah dilatih
│   ├── train_model.py                      # Skrip pelatihan ulang model dari dataset kuesioner (.xlsx)
│   └── requirements.txt                    # Daftar pustaka Python backend
├── frontend/
│   ├── src/
│   │   ├── App.jsx                         # Antarmuka utama React (Form 16 Atribut & Dashboard Hasil)
│   │   ├── App.css                         # Styling modern & responsif
│   │   ├── main.jsx                        # Entry point React
│   │   └── index.css                       # Global CSS
│   ├── index.html                          # Template HTML utama
│   ├── package.json                        # Konfigurasi dependensi frontend (React 19 + Vite)
│   └── vite.config.js                      # Konfigurasi proxy API (/api -> http://127.0.0.1:5000)
├── .gitignore                              # Konfigurasi file yang diabaikan Git
├── LICENSE                                 # Lisensi MIT
└── README.md                               # Dokumentasi proyek
```

---

## 🚀 Cara Menjalankan Sistem di Lokal

1. **Menjalankan Backend (Flask API — Port 5000):**
   ```powershell
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
2. **Menjalankan Frontend (React Vite — Port 5173):**
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
3. Buka **`http://localhost:5173`** di browser.

---

## 📄 Lisensi

Proyek ini dilisensikan di bawah **[MIT License](LICENSE)** — © 2026 Kelompok 6 Machine Learning, Fakultas Teknologi Informasi, Universitas Andalas.
