import React, { useEffect, useMemo, useState } from 'react';
import {
  Sparkles, RotateCcw, Loader, CircleAlert, CircleCheck, Lightbulb, ArrowRight, ArrowLeft, Timer, ListChecks, Target, ClipboardList,
} from 'lucide-react';
import './App.css';
import { apiUrl, FORM_KOSONG, LANGKAH, URUTAN_SOAL, JUMLAH_SOAL, terisi, CONTOH, SUB_PROMPT, SUB_FREK, fmt, keAtas } from './konstanta';
import { Soal, Segmen, Skala } from './komponen';
import HalamanHasil from './HalamanHasil';

// Penyimpanan sementara di tab browser (sessionStorage): tidak hilang saat refresh, terhapus saat tab ditutup.
// Dibungkus try/catch karena bisa diblokir browser.
const baca = (k, awal) => { try { const v = sessionStorage.getItem(k); return v ? JSON.parse(v) : awal; } catch { return awal; } };
// Hasil lama dari versi sebelumnya (tanpa tipe/status) tidak dipakai
const hasilValid = (h) => (h && h.tipe && h.status ? h : null);
const simpan = (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch { /* abaikan */ } };

function App() {
  const [info, setInfo] = useState(null);
  const [status, setStatus] = useState('memuat');
  const [tab, setTab] = useState('prediksi');
  const [halaman, setHalaman] = useState(() => (hasilValid(baca('sipinter_hasil', null)) ? 'hasil' : 'beranda'));          // beranda -> kuesioner -> hasil
  const [langkah, setLangkah] = useState(0);
  const [form, setForm] = useState(() => baca('sipinter_form', FORM_KOSONG));
  const [prediction, setPrediction] = useState(() => hasilValid(baca('sipinter_hasil', null)));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [tandaiKosong, setTandaiKosong] = useState(false);
  const [bukaContoh, setBukaContoh] = useState(false);

  // Ambil informasi model dan pilihan jawaban dari backend
  const muatInfo = (diam = false) => {
    if (!diam) setStatus('memuat');
    fetch(`${apiUrl}/info`)
      .then((r) => r.json())
      .then((d) => { if (!d.success) throw new Error(d.error); setInfo(d); setStatus('online'); })
      .catch(() => setStatus('offline'));
  };
  useEffect(() => { muatInfo(); }, []);
  // Jawaban dan hasil disimpan di browser, jadi tidak hilang kalau halaman di-refresh
  useEffect(() => { simpan('sipinter_form', form); }, [form]);
  useEffect(() => { simpan('sipinter_hasil', prediction); }, [prediction]);
  // Cadangan demo (tanpa tombol): buka alamat dengan ?contoh=tinggi / sedang / rendah untuk mengisi jawaban otomatis
  useEffect(() => {
    const k = new URLSearchParams(window.location.search).get('contoh');
    if (k && CONTOH[k]) pakaiContoh(k);
  }, []);
  // Jika backend belum siap, coba hubungkan ulang otomatis setiap 4 detik
  useEffect(() => {
    if (status !== 'offline') return undefined;
    const t = setInterval(() => muatInfo(true), 4000);
    return () => clearInterval(t);
  }, [status]);

  const set = (k, v) => { setForm((f) => ({ ...f, [k]: v })); setError(null); };
  const toggle = (k, t) => set(k, form[k].includes(t) ? form[k].filter((x) => x !== t) : [...form[k], t]);

  const terjawab = useMemo(() => URUTAN_SOAL.filter((k) => terisi(form[k])).length, [form]);
  const kosongDi = (i) => LANGKAH[i].soal.filter((k) => !terisi(form[k]));

  const pindahLangkah = (i) => { setLangkah(i); setTandaiKosong(false); setError(null); keAtas(); };
  // Cek baru: kalau sebelumnya sudah ada hasil, jawaban dikosongkan dulu supaya tidak terbawa
  const mulai = () => { if (prediction) { setForm(FORM_KOSONG); setPrediction(null); } setHalaman('kuesioner'); setTab('prediksi'); pindahLangkah(0); };

  // Lanjut ke langkah berikutnya hanya jika semua pertanyaan di langkah ini sudah dijawab
  const lanjut = () => {
    const kosong = kosongDi(langkah);
    if (kosong.length) {
      setTandaiKosong(true);
      setError(`Masih ada ${kosong.length} pertanyaan di bagian ini yang belum dijawab.`);
      document.getElementById(`soal-${URUTAN_SOAL.indexOf(kosong[0]) + 1}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (langkah < LANGKAH.length - 1) pindahLangkah(langkah + 1);
    else handlePredict();
  };

  // Fungsi handlePredict: kirim jawaban ke backend, lalu buka halaman hasil
  const handlePredict = async () => {
    setError(null);
    try {
      setLoading(true);
      const response = await fetch(`${apiUrl}/predict`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form),
      });
      const data = await response.json();
      if (!response.ok || !data.success) throw new Error(data.error || 'Terjadi kesalahan saat memproses prediksi.');
      setPrediction(data);
      setHalaman('hasil'); window.scrollTo({ top: 0 });
    } catch (err) {
      setError(err.message === 'Failed to fetch' ? 'Gagal menghubungi server. Pastikan backend Flask (python app.py) masih berjalan.' : err.message);
    } finally { setLoading(false); }
  };

  const ulangDariAwal = () => { setForm(FORM_KOSONG); setPrediction(null); mulai(); };
  const ubahJawaban = () => { setHalaman('kuesioner'); pindahLangkah(0); };
  const pakaiContoh = (k) => { setForm(CONTOH[k].data); setBukaContoh(false); setError(null); setTandaiKosong(false); setHalaman('kuesioner'); setTab('prediksi'); setLangkah(LANGKAH.length - 1); keAtas(); };

  if (status !== 'online') {
    return (
      <div className="layar-tengah">
        {status === 'memuat' ? (
          <div className="memuat"><Loader className="putar" size={26} /><p>Menghubungkan ke server model ...</p></div>
        ) : (
          <div className="offline">
            <div className="offline-ikon"><CircleAlert size={26} /></div>
            <h2>Server backend belum berjalan</h2>
            <p>Jalankan backend Flask terlebih dahulu dari folder <code>backend</code>:</p>
            <pre>python app.py</pre>
            <p className="kecil">Halaman ini akan terhubung otomatis setelah muncul <code>Running on http://127.0.0.1:5000</code> di terminal backend.</p>
            <button className="btn-utama" onClick={() => muatInfo()}><RotateCcw size={16} /> Coba hubungkan lagi</button>
          </div>
        )}
      </div>
    );
  }

  const P = info.pilihan, T = info.pertanyaan, M = info.model;
  // Tampilan setiap pertanyaan berdasarkan nama kolomnya
  const renderSoal = (k) => {
    const no = URUTAN_SOAL.indexOf(k) + 1;
    const props = { no, selesai: terisi(form[k]), belum: tandaiKosong && !terisi(form[k]) };
    const pendek = (x) => x.replace(' - ', '–');
    switch (k) {
      case 'prodi': return <Soal key={k} {...props} judul={T.prodi}><Segmen pilihan={P.prodi} nilai={form.prodi} onPilih={(v) => set('prodi', v)} /></Soal>;
      case 'semester': return <Soal key={k} {...props} judul={T.semester}><Segmen pilihan={P.semester} nilai={form.semester} onPilih={(v) => set('semester', v)} label={(x) => x.replace('Semester ', 'Smt ')} /></Soal>;
      case 'ipk': return <Soal key={k} {...props} judul={T.ipk}><Segmen pilihan={P.ipk} nilai={form.ipk} onPilih={(v) => set('ipk', v)} label={pendek} /></Soal>;
      case 'durasi': return <Soal key={k} {...props} judul={T.durasi}><Segmen pilihan={P.durasi} nilai={form.durasi} onPilih={(v) => set('durasi', v)} label={pendek} /></Soal>;
      case 'lama': return <Soal key={k} {...props} judul={T.lama}><Segmen pilihan={P.lama} nilai={form.lama} onPilih={(v) => set('lama', v)} label={pendek} /></Soal>;
      case 'tools':
      case 'tujuan':
        return (
          <Soal key={k} {...props} judul={T[k].replace(' (boleh pilih lebih dari satu)', '')} bantuan="Boleh pilih lebih dari satu.">
            <div className="chips">
              {P[k].map((t) => (
                <button type="button" key={t} className={form[k].includes(t) ? 'aktif' : ''} onClick={() => toggle(k, t)}>
                  {form[k].includes(t) && <CircleCheck size={14} />}{t}
                </button>
              ))}
            </div>
          </Soal>
        );
      case 'frekuensi':
        return (
          <Soal key={k} {...props} judul={T.frekuensi}>
            <div className="opsi4">
              {P.frekuensi.map((f) => (
                <button type="button" key={f} className={form.frekuensi === f ? 'aktif' : ''} onClick={() => set('frekuensi', f)}>
                  <b>{SUB_FREK[f][0]}</b><span>{SUB_FREK[f][1]}</span>
                </button>
              ))}
            </div>
          </Soal>
        );
      case 'prompt':
        return (
          <Soal key={k} {...props} judul={T.prompt}>
            <div className="opsi3">
              {P.prompt.map((p) => (
                <button type="button" key={p} className={form.prompt === p ? 'aktif' : ''} onClick={() => set('prompt', p)}>
                  <b>{SUB_PROMPT[p][0]}</b><span>{SUB_PROMPT[p][1]}</span>
                </button>
              ))}
            </div>
          </Soal>
        );
      case 'k2': case 'k3': case 'k5': case 'k8':
        return (
          <Soal key={k} {...props} judul={T[k]}>
            <div className="opsi3">
              {P[k].map((p) => {
                const [utama, ...sisa] = p.split(' (');
                return (
                  <button type="button" key={p} className={form[k] === p ? 'aktif' : ''} onClick={() => set(k, p)}>
                    <b>{utama}</b>{sisa.length > 0 && <span>{sisa.join(' (').replace(')', '')}</span>}
                  </button>
                );
              })}
            </div>
          </Soal>
        );
      default:
        return <Soal key={k} {...props} judul={T[k]}><Skala nilai={form[k]} onPilih={(v) => set(k, v)} skala={info.skala_sering} /></Soal>;
    }
  };

  const L = LANGKAH[langkah];
  const IkonL = L.ikon;

  return (
    <div className="app">
      {/* ================= NAVBAR ================= */}
      <header className="navbar">
        <div className="nav-dalam">
          <button className="brand" onClick={() => { setTab('prediksi'); setHalaman('beranda'); keAtas(); }}>
            <img src="/logo.png" alt="Logo SIPINTER" className="logo-img" />
            <div>
              <div className="brand-nama">SIPINTER</div>
              <div className="brand-sub">Sistem Prediksi Efisiensi Belajar · FTI Unand</div>
            </div>
          </button>
          <div className="status"><span className="dot" /> Model aktif</div>
        </div>
      </header>

      {/* ================= BERANDA ================= */}
      {tab === 'prediksi' && halaman === 'beranda' && (
        <main className="beranda">
          <section className="beranda-hero">
            <div className="beranda-teks">
              <span className="pill"><Sparkles size={14} /> Machine Learning · Logistic Regression</span>
              <h1>Seberapa efisien kamu belajar dengan bantuan AI?</h1>
              <p>Jawab beberapa pertanyaan singkat tentang cara kamu memakai AI saat belajar. SIPINTER akan memperkirakan seberapa efisien
                cara belajarmu, menunjukkan kebiasaan yang paling berpengaruh, dan memberi saran yang bisa langsung kamu coba.</p>
              <div className="beranda-aksi">
                <button className="btn-utama besar" onClick={mulai}>Mulai cek sekarang <ArrowRight size={18} /></button>
              </div>
              <div className="hero-stat">
                <div><ListChecks size={18} /><b>{JUMLAH_SOAL}</b><span>pertanyaan</span></div>
                <div><Timer size={18} /><b>±3</b><span>menit</span></div>
                <div><Target size={18} /><b>{fmt(M.metrik_cv.accuracy * 100, 0)}%</b><span>akurasi (CV)</span></div>
              </div>
            </div>
            <div className="beranda-logo"><img src="/logo.png" alt="" /></div>
          </section>

          <section className="cara-kerja">
            {[
              [ClipboardList, 'Jawab pertanyaan', `${JUMLAH_SOAL} pertanyaan dalam 3 bagian singkat: tentang kamu, cara memakai AI, dan kebiasaan belajarmu.`],
              [Sparkles, 'Model memprediksi', 'SIPINTER menghitung peluang cara belajarmu termasuk efisien.'],
              [Lightbulb, 'Kenali tipe belajarmu', 'Lihat tipe belajarmu, kekuatanmu, dan langkah yang bisa langsung kamu coba.'],
            ].map(([Ikon, judul, isi], i) => (
              <div className="kartu cara" key={judul}>
                <div className="cara-ikon"><Ikon size={20} /></div>
                <div className="cara-no">Langkah {i + 1}</div>
                <h3>{judul}</h3><p>{isi}</p>
              </div>
            ))}
          </section>
        </main>
      )}

      {/* ================= KUESIONER (3 LANGKAH) ================= */}
      {tab === 'prediksi' && halaman === 'kuesioner' && (
        <main className="kuesioner">
          <ol className="stepper">
            {LANGKAH.map((l, i) => {
              const Ikon = l.ikon;
              const selesai = kosongDi(i).length === 0;
              return (
                <li key={l.judul} className={`${i === langkah ? 'aktif' : ''} ${selesai ? 'beres' : ''}`}>
                  <button type="button" onClick={() => pindahLangkah(i)}>
                    <span className="step-ikon">{selesai && i !== langkah ? <CircleCheck size={18} /> : <Ikon size={18} />}</span>
                    <span className="step-teks"><b>{l.judul}</b><small>{l.soal.length - kosongDi(i).length}/{l.soal.length} terjawab</small></span>
                  </button>
                </li>
              );
            })}
          </ol>
          <div className="progress"><div style={{ width: `${(terjawab / JUMLAH_SOAL) * 100}%` }} /></div>
          <p className="progress-teks">{terjawab} dari {JUMLAH_SOAL} pertanyaan terjawab</p>

          <div className="kartu form">
            <div className="form-head">
              <div className="form-judul">
                <div className="form-ikon"><IkonL size={20} /></div>
                <div>
                  <div className="label-kecil">Bagian {langkah + 1} dari {LANGKAH.length}</div>
                  <h2>{L.judul}</h2>
                  <p>{L.sub}</p>
                </div>
              </div>
            </div>

            {langkah === 2 && <p className="petunjuk-skala">Jawab sesuai kebiasaanmu yang sebenarnya. Untuk pertanyaan berskala, 1 = tidak pernah dan 5 = selalu.</p>}
            {L.soal.map(renderSoal)}

            {error && <div className="pesan-error"><CircleAlert size={17} /> {error}</div>}

            <div className="aksi-langkah">
              <button type="button" className="btn-kedua" onClick={() => (langkah === 0 ? setHalaman('beranda') : pindahLangkah(langkah - 1))}>
                <ArrowLeft size={16} /> {langkah === 0 ? 'Beranda' : 'Kembali'}
              </button>
              <button type="button" className="btn-utama besar" onClick={lanjut} disabled={loading}>
                {loading ? <><Loader className="putar" size={18} /> Menganalisis...</>
                  : langkah < LANGKAH.length - 1 ? <><span>Lanjut<span className="sembunyi-hp"> ke {LANGKAH[langkah + 1].judul}</span></span><ArrowRight size={18} /></>
                    : <><span>Lihat hasil<span className="sembunyi-hp"> prediksi</span></span><Sparkles size={18} /></>}
              </button>
            </div>
          </div>
        </main>
      )}

      {/* ================= HASIL ================= */}
      {tab === 'prediksi' && halaman === 'hasil' && prediction && (
        <HalamanHasil prediction={prediction} M={M} onUbah={ubahJawaban} onUlang={ulangDariAwal}
          onBeranda={() => { setHalaman('beranda'); keAtas(); }} />
      )}

      <footer>SIPINTER · Kelompok 6 Machine Learning · Fakultas Teknologi Informasi Universitas Andalas</footer>
    </div>
  );
}

export default App;
