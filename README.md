# SIPINTER — Sistem Prediksi Indikator Tingkat Efisiensi Belajar Mahasiswa FTI Unand

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Logistic_Regression-F7931E?logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

Aplikasi web berbasis **Machine Learning (Logistic Regression)** untuk memprediksi apakah efisiensi belajar
mahasiswa **Fakultas Teknologi Informasi Universitas Andalas** termasuk **Tinggi** atau **Rendah** berdasarkan
pola penggunaan AI tools, lengkap dengan **penjelasan faktor** dan **saran belajar yang dihitung dari model**.

## Tim Pengembang (Kelompok 6 — Machine Learning)

| Nama | NIM |
| :--- | :---: |
| Hana Rahmadini | 2411523010 |
| Nadila Lailany Numai | 2411523025 |
| Larisa Alifia Handini | 2411523026 |

## Fitur Utama

1. **Tipe belajarmu dengan AI** — hasil ditampilkan seperti hasil tes kepribadian: Si Penyalin, Si Pembelajar Mandiri,
   Si Pemeriksa, Si Pengguna Aktif, atau Si Pembelajar Berkembang, lengkap dengan deskripsi dan status efisiensi
   (sudah efisien ≥ 60%, di batas efisien 40–60%, belum efisien < 40%) dari model Logistic Regression. Tipe dipilih
   sesuai hasil model sehingga tidak bertentangan dengan status.
2. **Gambaran kebiasaan** — empat spektrum: Bergantung–Mandiri, Menerima–Kritis, Menyalin–Mengolah, Mendadak–Terencana.
3. **Kekuatanmu** — kebiasaan yang sudah baik dan perlu dipertahankan.
4. **Langkah yang bisa dicoba** — maksimal 3 langkah: langkah dasar (berhenti copy-paste / minta penjelasan) bila perlu,
   lalu kebiasaan cara memakai AI yang paling menaikkan peluang, dengan target berikutnya, perbandingan dengan mahasiswa
   lain yang mirip, serta perkiraan peluang jangka pendek dan jangka panjang (semua kebiasaan di level sering).
5. **Detail perhitungan** — faktor yang berpengaruh, perbandingan dengan mahasiswa lain, ringkasan jawaban, dan
   perhitungan Logistic Regression (koefisien, nilai x, z, sigmoid).
6. **Simpan hasil** — halaman hasil bisa disimpan sebagai PDF (dengan tanggal); jawaban dan hasil tetap ada walau halaman
   di-refresh selama tab belum ditutup. Tampilan menyesuaikan layar HP.

## Metodologi Singkat

| Tahap | Keterangan |
|---|---|
| Data | 168 responden kuesioner (`data/kuisioner ML v2.xlsx`), termasuk 8 pertanyaan kebiasaan belajar dengan AI (K1–K8) |
| Target | Rata-rata Q17–Q23 ≥ 4 → **Tinggi** (92), selain itu **Rendah** (76) |
| Input yang tidak dipakai | Pernyataan sikap Q12–Q16 (mis. Q16 "AI bagian vital") karena isinya mirip target, dan jenis kelamin |
| Kebiasaan baru | K1 mencoba sendiri dulu, K2 jenis permintaan, K3 revisi prompt, K4 membandingkan dengan sumber lain, K5 cara memakai jawaban, K6 latihan soal, K7 belajar sebelum kuliah, K8 waktu memakai AI |
| Model | Logistic Regression, C = 0,1, L2 (dipilih dengan log-loss), batas keputusan 0,5 (sudah diuji 0,40–0,65) |
| Fitur sistem | 18 fitur (tanpa jenis kelamin dan tanpa Q12–Q16) |
| Dasar saran | 10 fitur yang arah koefisiennya stabil pada 200 bootstrap (≥ 90%) + bukti dari responden yang mirip |

| Model (CV 10-fold, 168 data) | Jumlah fitur | Akurasi | ROC AUC |
|---|:---:|:---:|:---:|
| Model acuan (dengan jenis kelamin) | 19 | 69,6% | 0,750 |
| **Model sistem** | **18** | **69,6%** | **0,729** |

Pada data uji (34 responden), model sistem memperoleh akurasi 70,6% dan AUC 0,737. Sebagai pembanding, model versi 1
tanpa Q16 hanya mencapai AUC 0,654; kebiasaan konkret K1–K8 mengembalikan kemampuan model tanpa bergantung pada
pernyataan yang mirip target.

## Struktur Folder

```text
Sistem-Prediksi-Efisiensi-Belajar/
├── jalankan-sistem.bat              # (Windows) install otomatis + menjalankan backend & frontend
├── README.md
├── LICENSE
├── data/
│   ├── kuisioner ML.xlsx            # data kuesioner Q1–Q23
│   └── kuisioner ML v2.xlsx         # data 168 responden lengkap dengan K1–K8 (dipakai model)
├── notebook/
│   └── Final_Project_ML_Kelompok6_v2.ipynb
├── backend/
│   ├── app.py                       # REST API Flask: /, /info, /predict + logika hasil
│   ├── konfigurasi.py               # fitur sistem, pilihan jawaban, teks pertanyaan
│   ├── train_model.py               # melatih ulang model (prosedur sama dengan notebook)
│   ├── test_api.py                  # pengujian otomatis API (python test_api.py)
│   ├── model_efisiensi_belajar.pkl  # model hasil training
│   ├── model_info.json              # metrik, koefisien, odds ratio
│   └── requirements.txt
└── frontend/
    ├── index.html, package.json, vite.config.js
    ├── public/  logo.png, favicon.png
    └── src/
        ├── main.jsx
        ├── App.jsx                  # beranda, form 3 bagian, kirim jawaban ke backend
        ├── HalamanHasil.jsx         # halaman hasil
        ├── komponen.jsx             # komponen pertanyaan
        ├── konstanta.js             # alamat API, pembagian langkah, fungsi bantu
        └── App.css, index.css
```

## Cara Menjalankan

Yang perlu di-install: **Python 3.10+** (centang *Add Python to PATH*) dan **Node.js 20.19+** (versi LTS).

### Cara cepat (Windows)
Klik dua kali **`jalankan-sistem.bat`**. Saat pertama kali, file ini membuat virtual environment dan menginstall
library (beberapa menit). Setelah itu backend dan frontend berjalan otomatis dan browser terbuka di
`http://localhost:5173`.

### Cara manual (2 terminal di VS Code)

**Terminal 1 — Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Berhasil jika muncul `[SUCCESS] Model 'model_efisiensi_belajar.pkl' berhasil dimuat.` dan
`Running on http://127.0.0.1:5000`.

**Terminal 2 — Frontend**
```bash
cd frontend
npm install
npm run dev
```
Buka `http://localhost:5173`. Langkah `venv`, `pip install`, dan `npm install` hanya perlu dilakukan sekali.

## Endpoint API

| Method | URL | Fungsi |
|---|---|---|
| GET | `/` | Status server dan model |
| GET | `/info` | Metrik model, faktor, pilihan jawaban, teks pertanyaan |
| POST | `/predict` | Prediksi + faktor + saran + detail perhitungan |

Contoh body `POST /predict`:
```json
{ "prodi": "Informatika", "semester": "Semester 5-6", "ipk": "3.51 - 4.00",
  "tools": ["ChatGPT", "Claude", "Google Gemini"], "frekuensi": "Setiap hari",
  "durasi": "1 - 2 jam", "lama": "> 1 tahun",
  "tujuan": ["Memahami konsep teori yang sulit", "Membantu coding/debugging/analisis logika"],
  "prompt": "Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan",
  "q11": 4, "q12": 2, "q13": 2, "q14": 2, "q15": 2, "q16": 5 }
```

## Melatih Ulang Model

```bash
cd backend
python train_model.py
```
Membaca `data/kuisioner ML.xlsx`, menjalankan prosedur yang sama dengan notebook, lalu menyimpan ulang
`model_efisiensi_belajar.pkl` dan `model_info.json`. Jika file model gagal dimuat (misalnya versi scikit-learn berbeda),
`app.py` menjalankan proses ini secara otomatis.

## Masalah yang Sering Terjadi

| Masalah | Solusi |
|---|---|
| Web menampilkan "Server backend belum berjalan" | Jalankan `python app.py` di folder `backend`, lalu klik *Coba hubungkan lagi* |
| `'python' is not recognized` | Install Python dengan opsi *Add Python to PATH*, atau gunakan `py` |
| PowerShell menolak `venv\Scripts\activate` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu ulangi |
| Port 5000 sudah dipakai | Tutup aplikasi lain yang memakai port 5000 |

## Keterbatasan

Efisiensi belajar diukur dari penilaian diri responden. Faktor Q16 (AI bagian vital dalam alur belajar) isinya mirip
dengan pertanyaan efisiensi sehingga sangat dominan. Hasil prediksi menunjukkan hubungan (asosiasi) dari 168 responden,
bukan hubungan sebab-akibat.

## Lisensi

Proyek ini dilisensikan di bawah [MIT License](LICENSE) — © 2026 Kelompok 6 Machine Learning, FTI Universitas Andalas.
