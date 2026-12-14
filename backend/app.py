"""
SIPINTER — Sistem Prediksi Indikator Tingkat Efisiensi Belajar Mahasiswa FTI Unand
Backend Flask (Kelompok 6 Machine Learning)

Endpoint:
  GET  /         -> status server dan model
  GET  /info     -> informasi model, metrik evaluasi, pilihan jawaban, dan teks pertanyaan
  POST /predict  -> menerima 18 jawaban kuesioner (tanpa jenis kelamin), mengembalikan prediksi, faktor, saran, dan detail perhitungan
"""
import json
import math
import os

import warnings

import joblib
import pandas as pd
import sklearn
from flask import Flask, jsonify, request
from flask_cors import CORS

from konfigurasi import FITUR_STABIL, FITUR_SISTEM, LABEL_FITUR, PERTANYAAN, PILIHAN, SKALA_SERING, SKALA_SETUJU

# Inisialisasi aplikasi Flask
app = Flask(__name__)
CORS(app)

FOLDER = os.path.dirname(os.path.abspath(__file__))
MODEL_FILENAME = 'model_efisiensi_belajar.pkl'
MODEL_PATH = os.path.join(FOLDER, MODEL_FILENAME)
INFO_PATH = os.path.join(FOLDER, 'model_info.json')

model = None
info_model = None


def load_model():
    """Memuat model .pkl dan model_info.json. Jika gagal (file tidak ada atau versi scikit-learn
    berbeda), model dilatih ulang otomatis dari data kuesioner."""
    global model, info_model
    try:
        with open(INFO_PATH, encoding='utf-8') as f:
            info_model = json.load(f)
        versi_model = info_model.get('versi_sklearn')
        if versi_model != sklearn.__version__:
            raise ValueError(f'model dibuat dengan scikit-learn {versi_model}, '
                             f'sedangkan yang terinstall {sklearn.__version__}')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            m = joblib.load(MODEL_PATH)
        if not hasattr(m, 'predict_proba'):
            raise ValueError('Objek tidak memiliki metode predict_proba')
        model = m
        print(f"[SUCCESS] Model '{MODEL_FILENAME}' berhasil dimuat. Fitur: {info_model['fitur_sistem']}")
    except Exception as e:
        print(f'[WARN] Gagal memuat model ({e}). Melatih ulang model dari data (sekitar 1 menit) ...')
        try:
            from train_model import latih
            model, info_model = latih()
            print('[SUCCESS] Model berhasil dilatih ulang.')
        except Exception as e2:
            model, info_model = None, None
            print(f'[ERROR] Gagal melatih model: {e2}')
    return model


load_model()


# ----------------------------------------------------------------------------- input
KOL_PILIHAN = ['prodi', 'semester', 'ipk', 'frekuensi', 'durasi', 'lama', 'prompt', 'k2', 'k3', 'k5', 'k8']
KOL_LIKERT = ['q11', 'k1', 'k4', 'k6', 'k7']   # skala frekuensi 1-5 (Tidak pernah - Selalu)


def hitung_daftar(data, kol_daftar, kol_angka, pesan):
    nilai = data.get(kol_daftar)
    if isinstance(nilai, list):
        n = len({str(v).strip() for v in nilai if str(v).strip()})
        return (n, None) if n >= 1 else (None, pesan)
    try:
        n = int(data.get(kol_angka))
    except (TypeError, ValueError):
        n = 0
    return (n, None) if n >= 1 else (None, pesan)


def validasi_input(data):
    """Memeriksa jawaban dari form. Mengembalikan (baris_fitur, pesan_error)."""
    baris = {}
    for kol in KOL_PILIHAN:
        nilai = str(data.get(kol, '')).strip()
        if nilai == '':
            return None, f"Pertanyaan '{PERTANYAAN[kol]}' wajib diisi."
        if nilai not in PILIHAN[kol]:
            return None, f"Pilihan '{nilai}' tidak dikenal untuk '{PERTANYAAN[kol]}'."
        baris[kol] = nilai

    n, pesan = hitung_daftar(data, 'tools', 'n_tools', 'Pilih minimal satu AI tools yang kamu gunakan.')
    if pesan:
        return None, pesan
    baris['n_tools'] = n
    n, pesan = hitung_daftar(data, 'tujuan', 'n_guna', 'Pilih minimal satu kegunaan AI.')
    if pesan:
        return None, pesan
    baris['n_guna'] = n

    for kol in KOL_LIKERT:
        try:
            nilai = int(data.get(kol))
        except (TypeError, ValueError):
            return None, f"Pertanyaan '{PERTANYAAN[kol]}' wajib diisi (1-5)."
        if not 1 <= nilai <= 5:
            return None, f"Jawaban '{PERTANYAAN[kol]}' harus bernilai 1 sampai 5."
        baris[kol] = nilai
    return {k: baris[k] for k in FITUR_SISTEM}, None


def teks_nilai(kol, v):
    if kol in KOL_LIKERT:
        return f'{v} - {SKALA_SERING[v]}'
    if kol == 'n_tools':
        return f'{v} tools'
    if kol == 'n_guna':
        return f'{v} kegunaan'
    return str(v)


def kolom_asal(nama):
    nama = nama.split('__', 1)[1]
    return nama.split('_', 1)[0] if nama.startswith(('prodi_', 'prompt_')) else nama


def peluang(baris):
    return float(model.predict_proba(pd.DataFrame([baris], columns=FITUR_SISTEM))[0, 1])


# ----------------------------------------------------------------------------- penjelasan
def rincian_perhitungan(baris):
    """b * x untuk setiap fitur model (x = nilai setelah encoding dan standardisasi)."""
    df = pd.DataFrame([baris], columns=FITUR_SISTEM)
    x = model['pre'].transform(df)[0]
    b = model['model'].coef_[0]
    b0 = float(model['model'].intercept_[0])
    rinci = []
    for nama, bj, xj in zip(model['pre'].get_feature_names_out(), b, x):
        kol = kolom_asal(nama)
        rinci.append({'kolom': kol, 'fitur': nama.split('__', 1)[1], 'koefisien': round(float(bj), 4),
                      'x': round(float(xj), 4), 'kontribusi': round(float(bj * xj), 4)})
    z = b0 + sum(r['kontribusi'] for r in rinci)
    return rinci, b0, z


# Langkah perbaikan: hanya kebiasaan yang bisa diubah DAN arah pengaruhnya stabil (bootstrap >= 90%)
def naik_pilihan(kol):
    return lambda v: PILIHAN[kol][min(PILIHAN[kol].index(v) + 1, len(PILIHAN[kol]) - 1)]


# Saran hanya untuk CARA memakai AI (bukan seberapa sering atau berapa banyak tools),
# dan hanya kebiasaan yang arah pengaruhnya stabil pada uji bootstrap (>= 90%).
NAIK = {
    'k1': lambda v: min(v + 1, 5), 'k4': lambda v: min(v + 1, 5), 'k6': lambda v: min(v + 1, 5),
    'k7': lambda v: min(v + 1, 5), 'k3': naik_pilihan('k3'), 'k8': naik_pilihan('k8'),
}
# Langkah dasar: cara memakai jawaban AI (K5) dan jenis permintaan (K2). Disarankan hanya jika masih di pilihan
# terendah, karena itulah inti kebiasaan menyalin. Peluangnya tetap dihitung model.
LANGKAH_DASAR = {'k5': naik_pilihan('k5'), 'k2': naik_pilihan('k2')}

SARAN = {
    'k5': ('Olah dulu jawaban AI sebelum dipakai',
           'Jangan langsung copy-paste. Baca jawabannya, pahami, lalu tulis ulang bagian penting dengan bahasamu sendiri.'),
    'k2': ('Minta penjelasan, bukan hanya jawaban jadi',
           'Tambahkan kalimat seperti "jelaskan langkahnya" di prompt-mu, supaya kamu paham cara mendapatkan jawabannya.'),
    'k1': ('Coba kerjakan sendiri dulu',
           'Pikirkan soalnya sendiri selama 10-15 menit. Kalau masih buntu, baru tanyakan ke AI bagian yang belum '
           'kamu pahami.'),
    'k4': ('Cek jawaban AI ke sumber lain',
           'Cocokkan jawaban AI dengan slide dosen atau buku. Kalau ada yang berbeda, tanyakan ke dosen atau teman.'),
    'k6': ('Latihan soal dengan bantuan AI',
           'Setelah selesai satu topik, minta AI membuat 5 soal. Kerjakan tanpa melihat jawaban, lalu minta AI '
           'memeriksa hasilmu.'),
    'k7': ('Pelajari materi sebelum kuliah',
           'Sebelum masuk kelas, minta AI merangkum topik yang akan dibahas. Kamu jadi lebih mudah mengikuti '
           'penjelasan dosen.'),
    'k3': ('Perbaiki prompt kalau jawabannya kurang pas',
           'Jangan langsung pakai jawaban pertama. Tambahkan keterangan, misalnya nama mata kuliah dan bentuk jawaban '
           'yang kamu mau, lalu tanyakan lagi.'),
    'k8': ('Pakai AI secara rutin, bukan hanya saat deadline',
           'Sisihkan waktu tetap, misalnya 30 menit setelah kuliah, untuk mengulang materi dengan AI.'),
}
# Deskripsi kebiasaan target, dipakai dalam kalimat perbandingan dengan mahasiswa lain
_SERING = lambda v: SKALA_SERING[v].lower()
DESKRIPSI = {
    'k5': lambda v: 'tidak langsung copy-paste jawaban AI' if v.startswith('Diedit') else 'menulis ulang jawaban AI dengan bahasa sendiri',
    'k2': lambda v: 'meminta penjelasan, tidak hanya jawaban jadi' if v.startswith('Campuran') else 'meminta penjelasan langkah ke AI',
    'k1': lambda v: f'mencoba sendiri dulu (minimal {_SERING(v)})',
    'k4': lambda v: f'mengecek jawaban AI ke sumber lain (minimal {_SERING(v)})',
    'k6': lambda v: f'latihan soal dengan AI (minimal {_SERING(v)})',
    'k7': lambda v: f'mempelajari materi sebelum kuliah dengan AI (minimal {_SERING(v)})',
    'k3': lambda v: ('merevisi prompt minimal 1-2 kali' if v.startswith('1-2') else 'merevisi prompt 3 kali atau lebih'),
    'k8': lambda v: ('memakai AI tidak hanya saat mendekati deadline' if v.startswith('Saat') else 'memakai AI secara rutin terjadwal'),
}
# Kebiasaan dianggap "sudah baik" jika levelnya sering/selalu (skala 1-5) atau pilihan tertinggi.
# Kebiasaan yang sudah baik tidak diberi saran lagi.
def sudah_baik(kol, v):
    if kol in ('k1', 'k4', 'k6', 'k7'):
        return v >= 4
    return PILIHAN[kol].index(v) == len(PILIHAN[kol]) - 1


KEKUATAN = {
    'k5': 'Kamu menulis ulang jawaban AI dengan bahasamu sendiri.',
    'k2': 'Kamu meminta penjelasan langkah, bukan hanya jawaban jadi.',
    'k1': 'Kamu terbiasa mencoba sendiri dulu sebelum bertanya ke AI.',
    'k4': 'Kamu rajin mengecek jawaban AI ke sumber lain.',
    'k6': 'Kamu memakai AI untuk latihan soal.',
    'k7': 'Kamu memakai AI untuk mempelajari materi sebelum kuliah.',
    'k3': 'Kamu mau memperbaiki prompt sampai jawabannya sesuai.',
    'k8': 'Kamu memakai AI secara rutin, tidak hanya saat deadline.',
}

# Data responden untuk pembanding "responden yang mirip denganmu"
try:
    from train_model import muat_data
    DATA_X, DATA_Y = muat_data()
except Exception as e:  # pragma: no cover
    print(f'[WARN] Data responden tidak dapat dimuat untuk pembanding: {e}')
    DATA_X, DATA_Y = None, None


def urutan(kol, v):
    if kol in PILIHAN and kol not in ('tools', 'tujuan', 'prodi'):
        return PILIHAN[kol].index(v)
    return v


def responden_mirip(baris):
    """Responden dengan semester dan frekuensi memakai AI yang sama (fallback: frekuensi saja)."""
    if DATA_X is None:
        return None, None, ''
    m = (DATA_X['semester'] == baris['semester']) & (DATA_X['frekuensi'] == baris['frekuensi'])
    ket = f"{baris['semester'].lower()} yang juga memakai AI {baris['frekuensi'].split(' (')[0].lower()}"
    if m.sum() < 12:
        m = DATA_X['frekuensi'] == baris['frekuensi']
        ket = f"yang juga memakai AI {baris['frekuensi'].split(' (')[0].lower()}"
    return DATA_X[m], DATA_Y[m], ket


def hitung_bukti(X, y, kol, target):
    nilai = X[kol].map(lambda v: urutan(kol, v))
    punya = nilai >= urutan(kol, target)
    t, r = y == 1, y == 0
    if t.sum() < 8 or r.sum() < 8:          # minimal 8 orang di tiap kelas supaya persentasenya tidak kebetulan
        return None
    return round(float(punya[t].mean()) * 100), round(float(punya[r].mean()) * 100)


def bukti_mirip(baris, kol, target):
    """Perbandingan dengan mahasiswa lain: persentase mahasiswa efisien vs kurang efisien yang sudah punya kebiasaan
    target. Dipakai kelompok yang mirip (semester dan frekuensi sama); jika perbedaannya tidak jelas, dipakai seluruh
    data. Ditampilkan hanya jika mayoritas mahasiswa efisien punya kebiasaan itu (>= 50%) dan selisihnya >= 15 poin."""
    if DATA_X is None:
        return None
    jelas = lambda h: h is not None and h[0] >= 50 and h[0] - h[1] >= 15
    X, y, ket = responden_mirip(baris)
    h = hitung_bukti(X, y, kol, target)
    if not jelas(h):
        X, y, ket = DATA_X, DATA_Y, ''
        h = hitung_bukti(X, y, kol, target)
        if not jelas(h):
            return None
    pt, pr = h
    siapa = f'{len(X)} mahasiswa {ket}' if ket else f'{len(X)} mahasiswa'
    return {'n': int(len(X)), 'kelompok': ket, 'persen_tinggi': pt, 'persen_rendah': pr,
            'kalimat': f'Dari {siapa}, {pt}% yang belajarnya efisien sudah {DESKRIPSI[kol](target)}. '
                       f'Pada yang belum efisien, angkanya {pr}%.'}


# Tipe belajar (aturan dari jawaban, bukan hasil model) supaya hasil mudah dipahami seperti hasil tes kepribadian.
TIPE = {
    'penyalin': {
        'nama': 'Si Penyalin', 'ikon': 'copy', 'warna': 'merah',
        'tagline': 'Tugas cepat selesai, tapi materinya belum tentu nempel.',
        'deskripsi': 'Kamu biasanya minta jawaban jadi ke AI, lalu langsung memakainya. Cara ini memang hemat waktu, '
                     'apalagi saat deadline sudah dekat. Masalahnya, yang mengerjakan sebenarnya AI, bukan kamu. '
                     'Akibatnya materi kuliah jadi sulit diingat dan kamu kesulitan saat ujian tanpa AI.',
        'kekuatan': ['Kamu tahu cara memanfaatkan AI untuk menyelesaikan tugas dengan cepat.'],
    },
    'mandiri': {
        'nama': 'Si Pembelajar Mandiri', 'ikon': 'compass', 'warna': 'hijau',
        'tagline': 'Pakai AI untuk berpikir, bukan untuk menggantikan.',
        'deskripsi': 'Kamu terbiasa mencoba sendiri dulu, lalu memakai AI untuk bagian yang benar-benar buntu. '
                     'Jawaban AI juga tidak langsung kamu telan, tapi kamu cocokkan dulu dengan materi kuliah. '
                     'Dengan cara ini, AI benar-benar membantumu paham, bukan cuma menyelesaikan tugas.',
        'kekuatan': ['Kamu tetap berpikir sendiri walaupun ada AI.', 'Kamu tidak mudah percaya pada jawaban AI.'],
    },
    'verifikator': {
        'nama': 'Si Pemeriksa', 'ikon': 'search', 'warna': 'biru',
        'tagline': 'Tidak gampang percaya, selalu dicek dulu.',
        'deskripsi': 'Kamu rajin mencocokkan jawaban AI dengan slide, buku, atau sumber lain. Kebiasaan ini membuatmu '
                     'jarang terjebak jawaban AI yang keliru. Langkah berikutnya, biasakan mencoba sendiri dulu sebelum '
                     'bertanya, supaya kemampuan berpikirmu ikut terlatih.',
        'kekuatan': ['Kamu kritis dan teliti terhadap jawaban AI.'],
    },
    'aktif': {
        'nama': 'Si Pengguna Aktif', 'ikon': 'zap', 'warna': 'hijau',
        'tagline': 'AI sudah jadi teman belajar yang membantu.',
        'deskripsi': 'Kamu memakai AI dengan cukup baik untuk belajar, tidak hanya untuk menyelesaikan tugas. '
                     'Beberapa kebiasaan masih bisa ditingkatkan supaya hasil belajarmu makin maksimal.',
        'kekuatan': ['Kamu sudah memakai AI sebagai bagian dari kebiasaan belajar.'],
    },
    'berkembang': {
        'nama': 'Si Pembelajar Berkembang', 'ikon': 'sprout', 'warna': 'kuning',
        'tagline': 'Sudah mulai, tinggal dibiasakan.',
        'deskripsi': 'Kamu sudah memakai AI untuk belajar, tapi beberapa kebiasaan penting belum rutin kamu lakukan, '
                     'misalnya mencoba sendiri dulu atau mengecek jawaban ke sumber lain. Kabar baiknya, perubahan kecil '
                     'pada satu atau dua kebiasaan saja sudah bisa membuat AI jauh lebih membantu.',
        'kekuatan': ['Kamu sudah terbuka memakai AI untuk belajar.'],
    },
}


def tipe_pengguna(p, baris):
    """Tipe dari kebiasaan, dibedakan menurut hasil model supaya tipe tidak bertentangan dengan status."""
    k1, k4 = baris['k1'], baris['k4']
    k5 = PILIHAN['k5'].index(baris['k5'])
    k2 = PILIHAN['k2'].index(baris['k2'])
    if p >= 0.5:                                   # model memprediksi efisien
        if k1 >= 4 and k4 >= 4:
            return 'mandiri'
        if k4 >= 4:
            return 'verifikator'
        return 'aktif'
    if k5 == 0 and k2 == 0:                        # model memprediksi belum efisien
        return 'penyalin'
    if k4 >= 4:
        return 'verifikator'
    return 'berkembang'


def dimensi_kebiasaan(baris):
    """Empat gambaran kebiasaan (0-100) dari jawaban, ditampilkan seperti spektrum pada tes kepribadian."""
    sk = lambda v: (v - 1) / 4                                   # skala 1-5 -> 0-1
    ur = lambda kol: PILIHAN[kol].index(baris[kol]) / (len(PILIHAN[kol]) - 1)
    data = [
        ('Bergantung', 'Mandiri', 0.6 * sk(baris['k1']) + 0.4 * ur('k2'),
         'Seberapa sering kamu mencoba sendiri dan minta penjelasan, bukan jawaban jadi.'),
        ('Menerima', 'Kritis', 0.5 * sk(baris['k4']) + 0.25 * sk(baris['q11']) + 0.25 * ur('k3'),
         'Seberapa sering kamu mengecek jawaban AI dan memperbaiki prompt.'),
        ('Menyalin', 'Mengolah', 0.6 * ur('k5') + 0.4 * sk(baris['k6']),
         'Apakah jawaban AI kamu tulis ulang dan kamu pakai untuk latihan.'),
        ('Mendadak', 'Terencana', 0.6 * ur('k8') + 0.4 * sk(baris['k7']),
         'Apakah AI kamu pakai rutin, atau hanya saat deadline.'),
    ]
    hasil = []
    for kiri, kanan, n, ket in data:
        n = round(n * 100)
        hasil.append({'kiri': kiri, 'kanan': kanan, 'nilai': n, 'keterangan': ket,
                      'dominan': kanan if n >= 50 else kiri, 'persen': n if n >= 50 else 100 - n})
    return hasil


# ----------------------------------------------------------------------------- routes
@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'status': 'online',
        'service': 'SIPINTER - API Prediksi Efisiensi Belajar Mahasiswa FTI Unand (Logistic Regression)',
        'model_loaded': model is not None,
        'model_file': MODEL_FILENAME,
        'fitur': FITUR_SISTEM,
    })


@app.route('/info', methods=['GET'])
def info():
    if model is None:
        return jsonify({'success': False, 'error': 'Model belum berhasil dimuat.'}), 500
    return jsonify({'success': True, 'model': info_model, 'pilihan': PILIHAN, 'pertanyaan': PERTANYAAN,
                    'skala_setuju': SKALA_SETUJU, 'skala_sering': SKALA_SERING})


@app.route('/predict', methods=['POST'])
def predict():
    global model
    if model is None and load_model() is None:
        return jsonify({'success': False, 'error': f"Model '{MODEL_FILENAME}' belum berhasil dimuat."}), 500

    try:
        data = request.get_json(force=True, silent=True)
        if not data:
            return jsonify({'success': False, 'error': 'Tidak ada data JSON yang diterima.'}), 400

        baris, pesan = validasi_input(data)
        if pesan:
            return jsonify({'success': False, 'error': pesan}), 400

        # 1. Prediksi
        p = peluang(baris)
        label = 'Tinggi' if p >= 0.5 else 'Rendah'
        jarak = abs(p - 0.5)
        keyakinan = 'Tinggi' if jarak >= 0.25 else ('Sedang' if jarak >= 0.1 else 'Rendah (dekat batas 50%)')

        # 2. Penjelasan: kontribusi setiap faktor terhadap skor z
        rinci, b0, z = rincian_perhitungan(baris)
        per_kolom = {}
        for r in rinci:
            per_kolom[r['kolom']] = per_kolom.get(r['kolom'], 0.0) + r['kontribusi']
        faktor = sorted([{'kolom': k, 'label': LABEL_FITUR[k], 'nilai': teks_nilai(k, baris[k]),
                          'kontribusi': round(v, 3), 'bisa_diubah': k in NAIK,
                          'stabil': k in FITUR_STABIL}
                         for k, v in per_kolom.items()], key=lambda d: -abs(d['kontribusi']))

        # 3. Saran berbasis model: perkiraan peluang jika satu kebiasaan dinaikkan satu tingkat
        def langkah(kol, baru):
            p_baru = peluang({**baris, kol: baru})
            judul, isi = SARAN[kol]
            return {'kolom': kol, 'judul': judul, 'saran': isi, 'bukti': bukti_mirip(baris, kol, baru),
                    'dari': teks_nilai(kol, baris[kol]), 'ke': teks_nilai(kol, baru),
                    'peluang_baru': round(p_baru * 100, 1), 'kenaikan': round((p_baru - p) * 100, 1)}

        # a. Langkah dasar (maksimal 1): kalau masih copy-paste langsung / minta jawaban jadi
        dasar = [langkah(k, f(baris[k])) for k, f in LANGKAH_DASAR.items() if PILIHAN[k].index(baris[k]) == 0]
        dasar = dasar[:1]
        # b. Langkah dari model: kebiasaan stabil yang paling menaikkan peluang
        dari_model = []
        for kol, naik in NAIK.items():
            baru = naik(baris[kol])
            if baru == baris[kol] or sudah_baik(kol, baris[kol]):
                continue
            r = langkah(kol, baru)
            if r['kenaikan'] > 0:
                dari_model.append(r)
        dari_model.sort(key=lambda d: (-d['kenaikan'], d['kolom']))
        rekomendasi = (dasar + dari_model)[:3]

        gabungan = None
        if len(rekomendasi) >= 2:
            semua = dict(baris)
            for r in rekomendasi:
                semua[r['kolom']] = (LANGKAH_DASAR.get(r['kolom']) or NAIK[r['kolom']])(baris[r['kolom']])
            gabungan = round(peluang(semua) * 100, 1)

        # c. Target jangka panjang: semua kebiasaan cara pakai sudah di level "sering"/pilihan terbaik
        ideal = dict(baris)
        for k in list(NAIK) + list(LANGKAH_DASAR):
            if not sudah_baik(k, baris[k]):
                ideal[k] = 4 if k in ('k1', 'k4', 'k6', 'k7') else PILIHAN[k][-1]
        p_ideal = round(peluang(ideal) * 100, 1)
        jika_sering = p_ideal if gabungan is not None and p_ideal > gabungan + 1 else None

        kekuatan = [KEKUATAN[k] for k in ['k1', 'k4', 'k2', 'k5', 'k3', 'k6', 'k7', 'k8'] if sudah_baik(k, baris[k])]

        # Status untuk pengguna: dekat 50% ditampilkan "di batas" karena model paling tidak yakin di sana
        if p >= 0.6:
            status = {'kode': 'ok', 'teks': 'Cara belajarmu sudah efisien'}
        elif p >= 0.4:
            status = {'kode': 'batas', 'teks': 'Cara belajarmu di batas efisien'}
        else:
            status = {'kode': 'belum', 'teks': 'Cara belajarmu belum efisien'}

        # 4. Pembanding dari data: responden dengan jawaban yang sama
        pembanding = []
        for kol in ['k1', 'k4', 'k6', 'k8']:
            d = info_model.get('pembanding', {}).get(kol, {}).get(str(baris[kol]))
            if d:
                pembanding.append({'kolom': kol, 'label': LABEL_FITUR[kol], 'nilai': teks_nilai(kol, baris[kol]),
                                   'n': d['n'], 'persen_tinggi': d['persen_tinggi']})
        catatan = None
        kode_tipe = tipe_pengguna(p, baris)
        tipe = TIPE[kode_tipe]

        return jsonify({
            'success': True,
            'prediction': label,
            'probabilitas': {'Tinggi': round(p * 100, 1), 'Rendah': round((1 - p) * 100, 1)},
            'keyakinan': keyakinan,
            'persona': tipe['nama'],
            'ringkasan': tipe['deskripsi'],
            'tipe': {'kode': kode_tipe, **tipe},
            'dimensi': dimensi_kebiasaan(baris),
            'status': status,
            'peluang_jika_sering': jika_sering,
            'faktor': faktor,
            'kekuatan': kekuatan,
            'pembanding': pembanding,
            'catatan': catatan,
            'rekomendasi': rekomendasi,
            'peluang_jika_semua_saran': gabungan,
            'perhitungan': {'intersep': round(b0, 4), 'rincian': rinci, 'z': round(z, 4),
                            'sigmoid': round(1 / (1 + math.exp(-z)), 4)},
            'input': {k: teks_nilai(k, v) for k, v in baris.items()},
        })
    except Exception as e:
        return jsonify({'success': False, 'error': f'Terjadi kesalahan saat memproses prediksi: {e}'}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f'Server Flask berjalan di http://127.0.0.1:{port}')
    app.run(host='127.0.0.1', port=port, debug=True)
