"""
Konfigurasi bersama untuk train_model.py dan app.py.
Isinya: nama kolom, pilihan jawaban kuesioner (harus SAMA PERSIS dengan data),
urutan kategori ordinal, fitur yang dipakai sistem, dan label yang mudah dibaca.
"""

# Nama kolom pendek (urutan sama dengan kolom file Excel kuesioner)
KOLOM = ['timestamp', 'jk', 'prodi', 'semester', 'ipk', 'tools', 'frekuensi', 'durasi', 'lama',
         'tujuan', 'prompt', 'q11', 'q12', 'q13', 'q14', 'q15', 'q16',
         'q17', 'q18', 'q19', 'q20', 'q21', 'q22', 'q23',
         'k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8']

ITEM_TARGET = ['q17', 'q18', 'q19', 'q20', 'q21', 'q22', 'q23']
AMBANG = 4.0                                   # skor rata-rata >= 4  -> efisiensi Tinggi

# Versi 2: Q12-Q16 (pernyataan sikap/perasaan, mis. Q16 "AI bagian vital") TIDAK dipakai sebagai fitur karena
# isinya mirip target (persepsi efisiensi). Diganti 8 pertanyaan kebiasaan konkret K1-K8.
FITUR = ['jk', 'prodi', 'semester', 'ipk', 'frekuensi', 'durasi', 'lama', 'prompt', 'n_tools', 'n_guna',
         'q11', 'k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8']

# Fitur yang dipakai sistem: semua fitur kecuali jenis kelamin (bukan kebiasaan yang bisa diubah).
FITUR_SISTEM = [f for f in FITUR if f != 'jk']
FITUR_KANDIDAT = FITUR_SISTEM

# Fitur yang arah pengaruhnya stabil pada uji bootstrap (>= 90%). Hanya fitur ini yang dijadikan dasar saran
# dan interpretasi; fitur lain tetap ikut dihitung model tetapi pengaruhnya kecil/tidak konsisten.
FITUR_STABIL = ['frekuensi', 'lama', 'prompt', 'n_tools', 'k1', 'k3', 'k4', 'k6', 'k7', 'k8']

# Jenis kolom untuk preprocessing
KOL_ORDINAL = ['semester', 'ipk', 'frekuensi', 'durasi', 'lama', 'k2', 'k3', 'k5', 'k8']
URUTAN = [['Semester 3-4', 'Semester 5-6', 'Semester 7-8'],
          ['2.50 - 2.75', '2.75 - 3.00', '3.01 - 3.50', '3.51 - 4.00'],
          ['Jarang (1-2 kali/bulan)', 'Kadang-kadang (1-2 kali/minggu)', 'Sering (3-5 kali/minggu)', 'Setiap hari'],
          ['< 30 menit', '30 menit - 1 jam', '1 - 2 jam', '> 2 jam'],
          ['< 3 bulan', '3 - 6 bulan', '6 bulan - 1 tahun', '> 1 tahun'],
          ['Meminta jawaban/hasil jadi', 'Campuran jawaban dan penjelasan', 'Meminta penjelasan langkah/cara'],
          ['Tidak pernah (langsung pakai jawaban pertama)', '1-2 kali', '3 kali atau lebih'],
          ['Copy-paste langsung', 'Diedit sedikit', 'Ditulis ulang dengan bahasa sendiri'],
          ['Hanya saat mendekati deadline', 'Saat ada tugas', 'Rutin terjadwal untuk belajar']]
KOL_NOMINAL = ['jk', 'prodi', 'prompt']
KOL_NUMERIK = ['q11', 'k1', 'k4', 'k6', 'k7', 'n_tools', 'n_guna']

# Pilihan jawaban untuk form web (harus sama persis dengan data)
PILIHAN = {
    'prodi': ['Informatika', 'Sistem Informasi', 'Teknik Komputer'],
    'semester': URUTAN[0],
    'ipk': URUTAN[1],
    'tools': ['ChatGPT', 'Claude', 'Google Gemini', 'Microsoft Copilot', 'Perplexity AI', 'DeepSeek', 'Lainnya'],
    'frekuensi': URUTAN[2],
    'durasi': URUTAN[3],
    'lama': URUTAN[4],
    'tujuan': ['Mengerjakan tugas kuliah', 'Memahami konsep teori yang sulit', 'Membantu coding/debugging/analisis logika',
               'Mencari referensi/riset materi', 'Merangkum/menyederhanakan materi', 'Brainstorming ide',
               'Menerjemahkan dokumen/bahasa', 'Lainnya'],
    'prompt': ['Langsung copy-paste soal/tugas tanpa modifikasi', 'Prompt singkat (1-2 kalimat)',
               'Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan'],
    'k2': URUTAN[5], 'k3': URUTAN[6], 'k5': URUTAN[7], 'k8': URUTAN[8],
}

# Teks pertanyaan (sama dengan kuesioner asli agar maknanya sama dengan data training)
PERTANYAAN = {
    'prodi': 'Program studi',
    'semester': 'Semester saat ini',
    'ipk': 'IPK terakhir',
    'tools': 'AI tools apa saja yang pernah/sering kamu gunakan untuk belajar?',
    'frekuensi': 'Seberapa sering kamu menggunakan AI tools untuk keperluan belajar/tugas kuliah?',
    'durasi': 'Berapa rata-rata durasi kamu menggunakan AI tools dalam sehari?',
    'lama': 'Sudah berapa lama kamu menggunakan AI tools untuk belajar?',
    'tujuan': 'Untuk apa saja kamu menggunakan AI tools? (boleh pilih lebih dari satu)',
    'prompt': 'Bagaimana cara utama kamu memberikan instruksi (prompt) ke AI?',
    'q11': 'Seberapa sering kamu memeriksa ulang/menguji hasil (kode/teks) dari AI sebelum dikumpulkan?',
    'k1': 'Seberapa sering kamu mencoba mengerjakan/memikirkan sendiri dulu sebelum bertanya ke AI?',
    'k2': 'Apa yang biasanya kamu minta ke AI?',
    'k3': 'Berapa kali biasanya kamu memperbaiki (revisi) prompt sampai mendapat jawaban yang sesuai?',
    'k4': 'Seberapa sering kamu membandingkan jawaban AI dengan sumber lain (slide dosen, buku, jurnal)?',
    'k5': 'Bagaimana kamu biasanya memakai jawaban dari AI?',
    'k6': 'Seberapa sering kamu meminta AI membuatkan latihan soal/kuis untuk menguji pemahamanmu?',
    'k7': 'Seberapa sering kamu memakai AI untuk mempelajari/merangkum materi sebelum kuliah?',
    'k8': 'Kapan biasanya kamu memakai AI untuk belajar?',
}

LABEL_FITUR = {
    'prodi': 'Program studi', 'semester': 'Semester', 'ipk': 'IPK', 'frekuensi': 'Frekuensi memakai AI',
    'durasi': 'Durasi harian memakai AI', 'lama': 'Lama memakai AI', 'prompt': 'Cara menulis prompt',
    'n_tools': 'Jumlah AI tools', 'n_guna': 'Jumlah kegunaan AI', 'q11': 'Kebiasaan memeriksa ulang hasil AI',
    'k1': 'Mencoba sendiri sebelum bertanya ke AI', 'k2': 'Jenis permintaan ke AI',
    'k3': 'Revisi prompt', 'k4': 'Membandingkan jawaban AI dengan sumber lain',
    'k5': 'Cara memakai jawaban AI', 'k6': 'Latihan soal dengan AI', 'k7': 'Belajar materi sebelum kuliah dengan AI',
    'k8': 'Waktu memakai AI',
}

SKALA_SETUJU = {1: 'Sangat tidak setuju', 2: 'Tidak setuju', 3: 'Netral', 4: 'Setuju', 5: 'Sangat setuju'}
SKALA_SERING = {1: 'Tidak pernah', 2: 'Jarang', 3: 'Kadang-kadang', 4: 'Sering', 5: 'Selalu'}
