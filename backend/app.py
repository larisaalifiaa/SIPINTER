import os
import pickle

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

# Inisialisasi aplikasi Flask
app = Flask(__name__)

CORS(app)

MODEL_FILENAME = 'model_efisiensi_belajar.joblib'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, MODEL_FILENAME)
FALLBACK_MODEL_PATH = os.path.join(os.path.dirname(BASE_DIR), MODEL_FILENAME)

lr_model = None

LABEL_FITUR = {
    'semester': 'Tingkat Semester',
    'ipk': 'Capaian IPK Saat Ini',
    'frekuensi': 'Frekuensi Menggunakan AI',
    'durasi': 'Durasi Rata-rata Belajar dengan AI',
    'lama': 'Lama Pengalaman Menggunakan AI',
    'jk_Perempuan': 'Profil Demografi Responden',
    'prodi_Sistem Informasi': 'Karakteristik Tugas Prodi (Sistem Informasi)',
    'prodi_Teknik Komputer': 'Karakteristik Tugas Prodi (Teknik Komputer)',
    'prompt_Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan': 'Gaya Prompt Rinci & Berkonteks',
    'prompt_Prompt singkat (1-2 kalimat)': 'Gaya Prompt Singkat (1-2 Kalimat)',
    'q11': 'Kebiasaan Mengecek Ulang Jawaban AI',
    'q12': 'Tingkat Kesulitan Jika Tanpa AI',
    'q13': 'Kebiasaan Langsung Tanya AI Sebelum Mencoba Sendiri',
    'q14': 'Sikap Langsung Percaya Penuh pada Jawaban AI',
    'q15': 'Kebiasaan Mengandalkan AI untuk Tugas Dasar',
    'q16': 'Peran Penting AI dalam Alur Belajar',
    'n_tools': 'Jumlah Variasi AI Tools yang Dipakai',
    'n_guna': 'Jumlah Variasi Kegunaan AI untuk Kuliah',
}


def load_model():
    global lr_model

    target_path = MODEL_PATH if os.path.exists(MODEL_PATH) else FALLBACK_MODEL_PATH
    if not os.path.exists(target_path):
        print(f"[ERROR] File model tidak ditemukan: {MODEL_PATH}")
        return None

    try:
        lr_model = joblib.load(target_path)
    except Exception:
        try:
            with open(target_path, 'rb') as f:
                lr_model = pickle.load(f)
        except Exception as e:
            print(f"[ERROR] Gagal memuat model: {e}")
            lr_model = None

    if lr_model is not None:
        print(f"[INFO] Model berhasil dimuat dari {target_path}")
    return lr_model


load_model()


def buat_saran_personal(row, prob_tinggi):
    strengths = []
    recommendations = []

    prodi = row['prodi']
    semester = row['semester']
    ipk = row['ipk']
    frek = row['frekuensi']
    durasi = row['durasi']
    lama = row['lama']
    prompt = row['prompt']
    n_tools = row['n_tools']
    n_guna = row['n_guna']
    q11 = row['q11']  # Cek ulang kebenaran hasil AI
    q12 = row['q12']  # Merasa kesulitan tanpa AI
    q13 = row['q13']  # Langsung tanya AI sebelum coba sendiri
    q14 = row['q14']  # Percaya penuh pada jawaban AI tanpa ragu
    q15 = row['q15']  # Mengandalkan AI untuk tugas dasar
    q16 = row['q16']  # AI bagian penting alur belajar

    # 1. Konteks Akademik (Prodi, Semester, IPK)
    fokus_prodi = {
        'Sistem Informasi': 'analisis sistem, perancangan basis data, dan pengembangan aplikasi bisnis',
        'Informatika': 'algoritma, pemrograman lanjut, dan kecerdasan buatan',
        'Teknik Komputer': 'pemrograman perangkat keras, jaringan, dan sistem tertanam (embedded system)',
    }.get(prodi, 'perkuliahan IT')

    if semester == 'Semester 7-8':
        recommendations.append({
            "judul": f"Optimalkan AI untuk Tugas Akhir ({prodi})",
            "saran": f"Di {semester}, fokuskan penggunaan AI untuk merapikan tinjauan pustaka, mencari celah penelitian (research gap), dan debugging proyek skripsi di bidang {fokus_prodi}."
        })
    elif semester == 'Semester 5-6':
        strengths.append(
            f"Sebagai mahasiswa {prodi} ({semester}), kamu berada di fase padat proyek mata kuliah keahlian ({fokus_prodi}) di mana efisiensi waktu sangat krusial."
        )
    else:
        recommendations.append({
            "judul": f"Perkuat Pondasi Dasar {prodi} di Semester Awal",
            "saran": f"Di {semester}, pastikan AI dipakai untuk memahami logika dasar {fokus_prodi}, bukan sekadar menyelesaikan tugas mingguan agar pondasi akademikmu kuat."
        })

    if ipk in ['2.50 - 2.75', '2.75 - 3.00']:
        recommendations.append({
            "judul": "Gunakan AI sebagai Tutor Pribadi untuk Mendongkrak IPK",
            "saran": f"Dengan capaian IPK saat ini ({ipk}), manfaatkan AI untuk membuat simulasi soal ujian dan meminta penjelasan ulang atas materi kuliah yang belum kamu kuasai di kelas."
        })
    elif ipk == '3.51 - 4.00':
        strengths.append(
            f"Capaian akademikmu sangat baik (IPK {ipk}), menunjukkan manajemen belajar yang sudah terarah."
        )

    # 2. Gaya Prompting (Atribut Prompt)
    if 'Prompt rinci' in prompt:
        strengths.append(
            "Kamu sudah terbiasa menulis instruksi (prompt) yang rinci dan berkonteks sehingga jawaban AI jauh lebih akurat."
        )
    elif 'Prompt singkat' in prompt:
        recommendations.append({
            "judul": "Lengkapi Prompt Singkatmu dengan Konteks & Peran",
            "saran": "Daripada hanya menulis 1–2 kalimat singkat, sebutkan konteks mata kuliah, bahasa pemrograman/metode yang dipakai, dan minta AI menjelaskan langkah-langkahnya."
        })
    else:
        recommendations.append({
            "judul": "Hentikan Kebiasaan Copy-Paste Soal Mentah-Mentah",
            "saran": "Langsung copy-paste soal membuat kamu kehilangan proses berpikir. Ubah dengan menuliskan pemahaman awalmu dulu, lalu tanya ke AI bagian mana yang keliru."
        })

    # 3. Verifikasi & Sikap Kritis (Q11 & Q14)
    if q11 >= 4:
        strengths.append(
            "Kamu disiplin memeriksa dan menguji ulang kebenaran kode/jawaban dari AI sebelum digunakan."
        )
    else:
        recommendations.append({
            "judul": "Wajib Uji Ulang Output AI (Cegah Halusinasi AI)",
            "saran": "Jangan langsung mengumpulkan hasil AI. Selalu jalankan ulang kodingan di editor atau cocokkan penjelasan teorinya dengan materi resmi dari dosen."
        })

    if q14 >= 4:
        recommendations.append({
            "judul": "Jangan Percaya 100% pada Jawaban Pertama AI",
            "saran": "AI bisa memberikan jawaban yang terdengar meyakinkan padahal keliru. Biasakan bertanya balik: 'Apa kelemahan atau kasus batas (edge-case) dari solusi ini?'"
        })
    elif q14 <= 2:
        strengths.append(
            "Kamu punya sikap kritis yang sehat dan tidak langsung percaya buta pada semua keluaran AI."
        )

    # 4. Inisiatif, Ketergantungan & Tugas Dasar (Q12, Q13, Q15)
    if q13 >= 4:
        recommendations.append({
            "judul": "Terapkan 'Aturan 15 Menit' Sebelum Membuka AI",
            "saran": "Karena kamu cenderung langsung bertanya ke AI saat melihat soal sulit, latih otakmu dengan mencoba menyusun alur solusi sendiri minimal 15 menit pertama."
        })
    elif q13 <= 2:
        strengths.append(
            "Kamu punya inisiatif bagus untuk mencoba memecahkan masalah sendiri dulu sebelum meminta bantuan AI."
        )

    if q15 >= 4:
        recommendations.append({
            "judul": "Kerjakan Tugas & Kodingan Dasar Secara Mandiri",
            "saran": "Mengandalkan AI untuk hal-hal mendasar bisa membuat kemampuan teknis dasarmu tumpul saat ujian tulis/praktikum tanpa bantuan AI."
        })
    elif q15 <= 2:
        strengths.append(
            "Kamu tetap mengerjakan konsep atau kodingan dasar secara mandiri tanpa bergantung pada AI."
        )

    if q12 >= 4:
        recommendations.append({
            "judul": "Latih Kemandirian Belajar Tanpa AI Secara Berkala",
            "saran": "Kamu merasa cukup kesulitan jika belajar tanpa AI. Cobalah sesekali merangkum materi atau menulis fungsi kode dari nol tanpa membuka tab AI sama sekali."
        })

    # 5. Integrasi Alur Belajar, Intensitas, Durasi, Pengalaman & Variasi (Q16, Frekuensi, Durasi, Lama, Tools, Guna)
    if q16 >= 4:
        strengths.append(
            "Kamu berhasil mengintegrasikan AI ke dalam alur belajarmu sehingga pekerjaan terasa lebih terstruktur dan cepat."
        )
    else:
        recommendations.append({
            "judul": "Jadikan AI Partner Diskusi, Bukan Sekadar Mesin Penjawab",
            "saran": "Agar efisiensi belajarmu naik signifikan, gunakan AI untuk merangkum PDF materi, membuat kuis latihan mandiri, dan berdiskusi layaknya asisten belajar."
        })

    if durasi == '> 2 jam' and (q12 >= 4 or q13 >= 4):
        recommendations.append({
            "judul": "Evaluasi Durasi Pemakaian AI (> 2 Jam/Hari)",
            "saran": "Durasi pakai AI yang lama tetapi disertai ketergantungan tinggi bisa jadi tanda kamu terlalu lama melakukan trial-error prompt tanpa memahami konsep intinya."
        })
    elif frek in ['Jarang (1-2 kali/bulan)', 'Kadang-kadang (1-2 kali/minggu)'] and lama == '< 3 bulan':
        recommendations.append({
            "judul": "Eksplorasi Fitur AI Lebih Rutin",
            "saran": "Karena kamu baru menggunakan AI dan frekuensinya masih jarang, cobalah rutin memakainya 3–5 kali seminggu untuk merangkum materi kuliah."
        })

    if n_tools <= 1 or n_guna <= 2:
        recommendations.append({
            "judul": f"Perluas Variasi Tools ({n_tools} Tool) & Kegunaan ({n_guna} Aktivitas)",
            "saran": "Kombinasikan lebih dari 1 AI (misal ChatGPT/Claude untuk diskusi kodingan dan Perplexity/Gemini untuk mencari referensi ilmiah) serta manfaatkan untuk lebih banyak aktivitas belajar."
        })
    else:
        strengths.append(
            f"Kamu fleksibel mengombinasikan {n_tools} AI tools untuk {n_guna} aktivitas belajar yang berbeda."
        )

    # Persona belajar berdasarkan prediksi model + pola jawaban
    if prob_tinggi >= 0.75 and q11 >= 4 and 'Prompt rinci' in prompt:
        persona = "Smart & Strategic AI Learner"
        ringkasan = "Kamu memanfaatkan AI secara strategis, terarah, dan tetap kritis. Kombinasi profil dan kebiasaan belajarmu membuat AI benar-benar mendongkrak efisiensi kuliahmu."
    elif prob_tinggi >= 0.5:
        if q12 >= 4 or q13 >= 4 or q15 >= 4:
            persona = "Fast Achiever (Waspada Ketergantungan)"
            ringkasan = "AI terbukti mempercepat penyelesaian tugas-tugas kuliahmu, tetapi ada indikasi ketergantungan yang perlu dikurangi agar pemahaman konsep mandirimu tetap kuat."
        else:
            persona = "Effective AI Adopter"
            ringkasan = "Pola pemakaian AI kamu sudah seimbang antara kecepatan kerja dan kemandirian berpikir, sehingga mendukung efisiensi belajar yang tinggi."
    else:
        if 'copy-paste' in prompt or q13 >= 4 or q15 >= 4:
            persona = "Passive AI User (Rawan Copy-Paste)"
            ringkasan = "Cara penggunaan AI kamu saat ini masih cenderung pasif (mencari jawaban instan), sehingga menurut model Logistic Regression belum menghasilkan efisiensi pemahaman belajar yang optimal."
        else:
            persona = "Underutilized AI Learner"
            ringkasan = "Kamu sebenarnya cukup mandiri, namun belum mengintegrasikan AI secara optimal ke dalam alur belajarmu sehari-hari sehingga dampaknya terhadap efisiensi waktu masih rendah."

    return {
        "persona": persona,
        "summary": ringkasan,
        "strengths": strengths[:4],
        "recommendations": recommendations[:5]
    }


@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "status": "online",
        "service": "Prediksi Tingkat Efisiensi Belajar Mahasiswa FTI Unand (Logistic Regression API)",
        "model_loaded": lr_model is not None,
        "model_file": MODEL_FILENAME
    })


@app.route('/predict', methods=['POST'])
def predict():
    global lr_model

    if lr_model is None:
        lr_model = load_model()
        if lr_model is None:
            return jsonify({
                "success": False,
                "error": f"Model '{MODEL_FILENAME}' belum berhasil dimuat. Pastikan file model ada di folder backend."
            }), 500

    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({
                "success": False,
                "error": "Body request harus berupa JSON."
            }), 400

        def norm_str(val, default=''):
            return str(val if val is not None else default).replace('\u2013', '-').strip()

        jk = norm_str(data.get('jk'), 'Perempuan')
        prodi = norm_str(data.get('prodi'), 'Sistem Informasi')
        semester = norm_str(data.get('semester'), 'Semester 5-6')
        if semester == 'Semester 1-2':
            semester = 'Semester 3-4'
        ipk = norm_str(data.get('ipk'), '3.01 - 3.50')
        frekuensi = norm_str(data.get('frekuensi'), 'Sering (3-5 kali/minggu)')
        durasi = norm_str(data.get('durasi'), '1 - 2 jam')
        lama = norm_str(data.get('lama'), '> 1 tahun')
        if lama == '6 - 12 bulan':
            lama = '6 bulan - 1 tahun'
        prompt = norm_str(
            data.get('prompt'),
            'Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan'
        )

        tools_list = data.get('tools')
        if isinstance(tools_list, list):
            n_tools = len(tools_list)
        else:
            n_tools = int(data.get('n_tools', 1))

        tujuan_list = data.get('tujuan')
        if isinstance(tujuan_list, list):
            n_guna = len(tujuan_list)
        else:
            n_guna = int(data.get('n_guna', 1))

        if n_tools < 1:
            return jsonify({
                "success": False,
                "error": "Pilih minimal 1 AI Tools yang biasa kamu gunakan."
            }), 400

        if n_guna < 1:
            return jsonify({
                "success": False,
                "error": "Pilih minimal 1 kegunaan AI dalam kegiatan belajarmu."
            }), 400

        q_vals = {}
        for i in range(11, 17):
            k = f'q{i}'
            raw_q = data.get(k, 3)
            val_q = int(float(str(raw_q)))
            val_q = max(1, min(5, val_q))
            q_vals[k] = val_q

        row_dict = {
            'jk': jk,
            'prodi': prodi,
            'semester': semester,
            'ipk': ipk,
            'frekuensi': frekuensi,
            'durasi': durasi,
            'lama': lama,
            'prompt': prompt,
            'n_tools': n_tools,
            'n_guna': n_guna,
            'q11': q_vals['q11'],
            'q12': q_vals['q12'],
            'q13': q_vals['q13'],
            'q14': q_vals['q14'],
            'q15': q_vals['q15'],
            'q16': q_vals['q16']
        }
        input_data = pd.DataFrame([row_dict])

        pred_num = int(lr_model.predict(input_data)[0])
        proba_arr = lr_model.predict_proba(input_data)[0]
        prob_rendah = float(proba_arr[0])
        prob_tinggi = float(proba_arr[1])

        predicted_label = "Efisiensi Belajar Tinggi" if pred_num == 1 else "Efisiensi Belajar Rendah"
        kategori_singkat = "Tinggi" if pred_num == 1 else "Rendah"

        probabilities = [
            {
                "category": "Efisiensi Belajar Tinggi",
                "percentage": round(prob_tinggi * 100, 1)
            },
            {
                "category": "Efisiensi Belajar Rendah",
                "percentage": round(prob_rendah * 100, 1)
            }
        ]

        faktor_utama = []
        semua_faktor = []
        skor_linear_z = None
        try:
            pre = lr_model.named_steps['pre']
            clf = lr_model.named_steps['model']
            x_std = pre.transform(input_data)[0]
            coefs = clf.coef_[0]
            b0 = float(clf.intercept_[0])
            skor_linear_z = round(float(b0 + np.sum(coefs * x_std)), 3)

            raw_names = [n.split('__', 1)[1] for n in pre.get_feature_names_out()]
            contributions = []
            for fname, coef_val, x_val in zip(raw_names, coefs, x_std):
                kontribusi = float(coef_val * x_val)
                if abs(coef_val) <= 1e-6:
                    arah = "Netral (Diseleksi L1 Regularization)"
                elif kontribusi >= 0:
                    arah = "Mendukung Efisiensi"
                else:
                    arah = "Menghambat Efisiensi"
                contributions.append({
                    "feature_key": fname,
                    "feature_name": LABEL_FITUR.get(fname, fname),
                    "coefficient": round(float(coef_val), 3),
                    "odds_ratio": round(float(np.exp(coef_val)), 3),
                    "standardized_val": round(float(x_val), 3),
                    "contribution": round(kontribusi, 3),
                    "direction": arah
                })
            contributions.sort(key=lambda item: (abs(item["contribution"]), abs(item["coefficient"])), reverse=True)
            faktor_utama = [c for c in contributions if abs(c["coefficient"]) > 1e-6][:5]
            semua_faktor = contributions
        except Exception as e_exp:
            print(f"[WARN] Gagal menghitung kontribusi fitur: {e_exp}")

        advice = buat_saran_personal(row_dict, prob_tinggi)

        return jsonify({
            "success": True,
            "prediction": predicted_label,
            "category": kategori_singkat,
            "probability_high": round(prob_tinggi * 100, 1),
            "probability_low": round(prob_rendah * 100, 1),
            "linear_score_z": skor_linear_z,
            "probabilities": probabilities,
            "top_factors": faktor_utama,
            "all_factors": semua_faktor,
            "advice": advice,
            "input_summary": row_dict
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Terjadi kesalahan saat memproses prediksi: {str(e)}"
        }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Server Flask berjalan di http://127.0.0.1:{port}")
    app.run(host='127.0.0.1', port=port, debug=True)
