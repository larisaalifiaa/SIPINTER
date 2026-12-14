"""
Pengujian otomatis API SIPINTER.
Jalankan dari folder backend:  python test_api.py
"""
from app import app

KLIEN = app.test_client()

RENDAH = dict(prodi='Teknik Komputer', semester='Semester 3-4', ipk='2.75 - 3.00', tools=['ChatGPT'],
              frekuensi='Jarang (1-2 kali/bulan)', durasi='< 30 menit', lama='< 3 bulan',
              tujuan=['Mengerjakan tugas kuliah'], prompt='Langsung copy-paste soal/tugas tanpa modifikasi',
              q11=2, k1=2, k2='Meminta jawaban/hasil jadi', k3='Tidak pernah (langsung pakai jawaban pertama)',
              k4=2, k5='Copy-paste langsung', k6=1, k7=1, k8='Hanya saat mendekati deadline')

TINGGI = dict(prodi='Informatika', semester='Semester 5-6', ipk='3.51 - 4.00',
              tools=['ChatGPT', 'Claude', 'Google Gemini'], frekuensi='Setiap hari', durasi='1 - 2 jam',
              lama='> 1 tahun', tujuan=['Memahami konsep teori yang sulit', 'Membantu coding/debugging/analisis logika',
                                        'Mencari referensi/riset materi', 'Merangkum/menyederhanakan materi'],
              prompt='Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan',
              q11=4, k1=4, k2='Meminta penjelasan langkah/cara', k3='3 kali atau lebih', k4=4,
              k5='Ditulis ulang dengan bahasa sendiri', k6=4, k7=4, k8='Rutin terjadwal untuk belajar')


def kirim(data):
    return KLIEN.post('/predict', json=data).get_json()


def test_info():
    d = KLIEN.get('/info').get_json()
    assert d['success'] and len(d['model']['fitur_sistem']) == 18


def test_profil_kurang():
    d = kirim(RENDAH)
    assert d['success']
    assert d['prediction'] == 'Rendah' and d['status']['kode'] == 'belum'
    assert d['tipe']['kode'] == 'penyalin'
    assert abs(d['probabilitas']['Tinggi'] + d['probabilitas']['Rendah'] - 100) < 0.2
    assert 1 <= len(d['rekomendasi']) <= 3
    assert d['rekomendasi'][0]['kolom'] == 'k5'          # Si Penyalin: langkah pertama berhenti copy-paste
    kolom = {r['kolom'] for r in d['rekomendasi']}
    assert not kolom & {'frekuensi', 'n_tools', 'lama', 'prompt'}   # saran hanya cara memakai AI


def test_profil_baik():
    d = kirim(TINGGI)
    assert d['success'] and d['prediction'] == 'Tinggi' and d['status']['kode'] == 'ok'
    assert d['tipe']['kode'] == 'mandiri'
    assert d['rekomendasi'] == []                         # kebiasaan sudah baik -> tidak dipaksa diberi saran
    assert len(d['kekuatan']) >= 6


def test_tipe_tidak_bertentangan():
    for data in (RENDAH, TINGGI):
        d = kirim(data)
        efisien = d['probabilitas']['Tinggi'] >= 50
        if efisien:
            assert d['tipe']['kode'] in ('mandiri', 'verifikator', 'aktif')
        else:
            assert d['tipe']['kode'] in ('penyalin', 'verifikator', 'berkembang')


def test_validasi():
    d = kirim({**RENDAH, 'k1': 9})
    assert not d['success']
    data = dict(RENDAH); data.pop('k4')
    assert not kirim(data)['success']
    assert not kirim({**RENDAH, 'tools': []})['success']


if __name__ == '__main__':
    uji = [f for n, f in sorted(globals().items()) if n.startswith('test_')]
    for f in uji:
        f()
        print(f'[OK] {f.__name__}')
    print(f'Semua {len(uji)} pengujian berhasil.')
