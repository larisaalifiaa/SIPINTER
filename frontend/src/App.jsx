import React, { useState } from 'react';
import './App.css';

const DAFTAR_TOOLS = [
  { id: 'ChatGPT', icon: '🤖', label: 'ChatGPT' },
  { id: 'Google Gemini', icon: '✨', label: 'Google Gemini' },
  { id: 'Claude', icon: '🧠', label: 'Claude' },
  { id: 'Microsoft Copilot', icon: '💻', label: 'GitHub / MS Copilot' },
  { id: 'Perplexity AI', icon: '🔍', label: 'Perplexity AI' },
  { id: 'DeepSeek', icon: '🚀', label: 'DeepSeek' },
];

const DAFTAR_TUJUAN = [
  { id: 'Mengerjakan tugas kuliah', label: '📝 Bantu tugas kuliah' },
  { id: 'Membantu coding/debugging/analisis logika', label: '💻 Ngoding & debugging' },
  { id: 'Memahami konsep teori yang sulit', label: '📚 Pahamin materi sulit' },
  { id: 'Mencari referensi/riset materi', label: '🔎 Cari referensi / jurnal' },
  { id: 'Merangkum/menyederhanakan materi', label: '📄 Rangkum slide / PDF' },
  { id: 'Brainstorming ide', label: '💡 Cari ide proyek' },
];

const PILIHAN_PROMPT = [
  {
    value: 'Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan',
    title: '🎯 Rinci & Terarah',
    desc: 'Menjelaskan konteks matkul, peran AI, dan format jawaban yang diinginkan.',
  },
  {
    value: 'Prompt singkat (1-2 kalimat)',
    title: '💬 Singkat (1–2 Kalimat)',
    desc: 'Langsung menanyakan inti pertanyaan secara singkat.',
  },
  {
    value: 'Langsung copy-paste soal/tugas tanpa modifikasi',
    title: '⚡ Copy-Paste Soal Langsung',
    desc: 'Menyalin soal dari tugas/kuis langsung ke AI tanpa diubah.',
  },
];

const OPSI_SKALA = [
  { val: 1, label: 'Tidak Pernah' },
  { val: 2, label: 'Jarang' },
  { val: 3, label: 'Kadang' },
  { val: 4, label: 'Sering' },
  { val: 5, label: 'Selalu' },
];

const PERTANYAAN_SIKAP = [
  {
    key: 'q11',
    badge: 'Verifikasi & Akurasi',
    question: 'Kalau AI kasih jawaban atau kodingan, apakah kamu cek dan uji ulang kebenarannya?',
    hint: 'Mengecek ulang logika kodingan atau mencocokkan teori dengan materi dosen.',
  },
  {
    key: 'q12',
    badge: 'Ketergantungan Belajar',
    question: 'Apakah kamu merasa kesulitan mengerjakan tugas kuliah kalau tidak dibantu AI?',
    hint: 'Seberapa bingung kamu jika harus menyelesaikan tugas tanpa membuka AI.',
  },
  {
    key: 'q13',
    badge: 'Inisiatif Berpikir',
    question: 'Saat dapat tugas sulit, apakah kamu langsung tanya AI sebelum mencoba mikir sendiri?',
    hint: 'Langsung membuka prompt AI tanpa mencoba menyusun solusi mandiri terlebih dahulu.',
  },
  {
    key: 'q14',
    badge: 'Sikap Kritis',
    question: 'Apakah kamu langsung percaya penuh sama jawaban AI tanpa meragukan isinya?',
    hint: 'Menerima hasil AI mentah-mentah tanpa curiga ada halusinasi atau salah konsep.',
  },
  {
    key: 'q15',
    badge: 'Kemandirian Tugas Dasar',
    question: 'Untuk tugas atau kodingan yang masih dasar, apakah kamu tetap mengandalkan AI?',
    hint: 'Memakai AI bahkan untuk hal-hal mendasar yang sebenarnya sudah diajarkan di kelas.',
  },
  {
    key: 'q16',
    badge: 'Integrasi Alur Belajar',
    question: 'Apakah AI sudah jadi bagian penting yang bikin alur belajarmu jauh lebih lancar?',
    hint: 'AI membantu merangkum materi, diskusi konsep, dan mempercepat pekerjaan kuliah.',
  },
];

function App() {
  // Bagian 1: 4 Atribut Profil Mahasiswa
  const [prodi, setProdi] = useState('Sistem Informasi');
  const [semester, setSemester] = useState('Semester 5-6');
  const [ipk, setIpk] = useState('3.01 - 3.50');
  const [jk, setJk] = useState('Perempuan');

  // Bagian 2: 6 Atribut Pola & Intensitas Pemakaian AI
  const [tools, setTools] = useState(['ChatGPT', 'Google Gemini']);
  const [tujuan, setTujuan] = useState([
    'Membantu coding/debugging/analisis logika',
    'Memahami konsep teori yang sulit',
    'Mengerjakan tugas kuliah',
  ]);
  const [frekuensi, setFrekuensi] = useState('Sering (3-5 kali/minggu)');
  const [durasi, setDurasi] = useState('1 - 2 jam');
  const [lama, setLama] = useState('> 1 tahun');
  const [prompt, setPrompt] = useState(
    'Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan'
  );

  // Bagian 3: 6 Atribut Sikap & Kebiasaan Belajar (q11 s/d q16 lengkap sendiri-sendiri)
  const [sikap, setSikap] = useState({
    q11: 4,
    q12: 3,
    q13: 2,
    q14: 2,
    q15: 2,
    q16: 4,
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showTechDetail, setShowTechDetail] = useState(false);

  const apiUrl = '/api';

  const toggleItem = (list, setList, item) => {
    if (list.includes(item)) {
      setList(list.filter((i) => i !== item));
    } else {
      setList([...list, item]);
    }
  };

  const ubahSikap = (key, val) => {
    setSikap((prev) => ({ ...prev, [key]: val }));
  };

  const pakaiPresetMandiri = () => {
    setJk('Perempuan');
    setProdi('Sistem Informasi');
    setSemester('Semester 5-6');
    setIpk('3.51 - 4.00');
    setLama('> 1 tahun');
    setTools(['ChatGPT', 'Google Gemini', 'Claude']);
    setTujuan([
      'Mengerjakan tugas kuliah',
      'Mencari referensi/riset materi',
      'Membantu coding/debugging/analisis logika',
      'Memahami konsep teori yang sulit',
    ]);
    setFrekuensi('Setiap hari');
    setDurasi('1 - 2 jam');
    setPrompt('Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan');
    setSikap({
      q11: 5,
      q12: 2,
      q13: 2,
      q14: 2,
      q15: 2,
      q16: 5,
    });
    setError(null);
  };

  const pakaiPresetCopyPaste = () => {
    setJk('Laki-laki');
    setProdi('Teknik Komputer');
    setSemester('Semester 3-4');
    setIpk('2.75 - 3.00');
    setLama('< 3 bulan');
    setTools(['ChatGPT']);
    setTujuan(['Mengerjakan tugas kuliah']);
    setFrekuensi('Jarang (1-2 kali/bulan)');
    setDurasi('< 30 menit');
    setPrompt('Langsung copy-paste soal/tugas tanpa modifikasi');
    setSikap({
      q11: 2,
      q12: 4,
      q13: 5,
      q14: 5,
      q15: 4,
      q16: 2,
    });
    setError(null);
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setError(null);

    if (tools.length === 0) {
      setError('Pilih minimal 1 AI Tools yang pernah kamu pakai ya.');
      return;
    }
    if (tujuan.length === 0) {
      setError('Pilih minimal 1 kegunaan AI buat kuliahmu ya.');
      return;
    }

    setLoading(true);
    setPrediction(null);

    try {
      const payload = {
        jk,
        prodi,
        semester,
        ipk,
        lama,
        tools,
        n_tools: tools.length,
        tujuan,
        n_guna: tujuan.length,
        frekuensi,
        durasi,
        prompt,
        q11: sikap.q11,
        q12: sikap.q12,
        q13: sikap.q13,
        q14: sikap.q14,
        q15: sikap.q15,
        q16: sikap.q16,
      };

      const response = await fetch(`${apiUrl}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.error || 'Terjadi kesalahan saat menganalisis.');
      }

      setPrediction(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Gagal terhubung ke server backend. Pastikan server Flask (app.py) sudah dijalankan.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="card">
        {/* Header */}
        <div className="header">
          <div className="badge-kelompok">
            ✨ SIPINTER • Sistem Prediksi Indikator Tingkat Efisiensi Belajar
          </div>
          <h1>Evaluasi Efisiensi & Saran Belajar Mahasiswa FTI Unand</h1>
          <p>
            Analisis seberapa efektif pola penggunaan AI kamu dalam perkuliahan berdasarkan{' '}
            <b>16 indikator profil, intensitas, dan kebiasaan belajar</b>, lengkap dengan
            rekomendasi personal.
          </p>
        </div>

        {/* Bar Simulasi Cepat */}
        <div className="top-bar">
          <div className="preset-group">
            <span className="preset-label">Coba simulasi profil:</span>
            <button type="button" onClick={pakaiPresetMandiri} className="btn-chip-preset">
              🌟 Mahasiswa Kritis & Terarah
            </button>
            <button type="button" onClick={pakaiPresetCopyPaste} className="btn-chip-preset">
              ⚠️ Mahasiswa Cenderung Copy-Paste
            </button>
          </div>
          <span className="attr-counter">✅ 16 Atribut Kuesioner Aktif</span>
        </div>

        <form onSubmit={handlePredict} className="form">
          {/* BAGIAN 1: 4 ATRIBUT PROFIL AKADEMIK */}
          <div className="section-box">
            <div className="section-header-row">
              <div className="section-title">1. Profil Akademik Mahasiswa</div>
              <span className="section-badge">4 Atribut</span>
            </div>
            <div className="grid-4">
              <div className="form-group">
                <label className="q-title">Program Studi</label>
                <select
                  value={prodi}
                  onChange={(e) => setProdi(e.target.value)}
                  className="input-field"
                >
                  <option value="Sistem Informasi">Sistem Informasi</option>
                  <option value="Teknik Komputer">Teknik Komputer</option>
                  <option value="Informatika">Informatika</option>
                </select>
              </div>

              <div className="form-group">
                <label className="q-title">Semester Saat Ini</label>
                <select
                  value={semester}
                  onChange={(e) => setSemester(e.target.value)}
                  className="input-field"
                >
                  <option value="Semester 3-4">Semester 1 – 4</option>
                  <option value="Semester 5-6">Semester 5 – 6</option>
                  <option value="Semester 7-8">Semester 7 – 8</option>
                </select>
              </div>

              <div className="form-group">
                <label className="q-title">Rentang IPK Terakhir</label>
                <select
                  value={ipk}
                  onChange={(e) => setIpk(e.target.value)}
                  className="input-field"
                >
                  <option value="2.50 - 2.75">2.50 – 2.75</option>
                  <option value="2.75 - 3.00">2.75 – 3.00</option>
                  <option value="3.01 - 3.50">3.01 – 3.50</option>
                  <option value="3.51 - 4.00">3.51 – 4.00</option>
                </select>
              </div>

              <div className="form-group">
                <label className="q-title">Jenis Kelamin</label>
                <select
                  value={jk}
                  onChange={(e) => setJk(e.target.value)}
                  className="input-field"
                >
                  <option value="Perempuan">Perempuan</option>
                  <option value="Laki-laki">Laki-laki</option>
                </select>
              </div>
            </div>
          </div>

          {/* BAGIAN 2: 6 ATRIBUT POLA & INTENSITAS PEMAKAIAN AI */}
          <div className="section-box">
            <div className="section-header-row">
              <div className="section-title">2. Pola & Intensitas Pemakaian AI</div>
              <span className="section-badge">6 Atribut</span>
            </div>

            <div className="question-block">
              <label className="q-title">
                AI apa saja yang biasa kamu gunakan?{' '}
                <span className="sub-hint">({tools.length} dipilih — boleh pilih beberapa)</span>
              </label>
              <div className="chip-grid">
                {DAFTAR_TOOLS.map((t) => (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => toggleItem(tools, setTools, t.id)}
                    className={`choice-chip ${tools.includes(t.id) ? 'selected' : ''}`}
                  >
                    <span>{t.icon}</span>
                    <span>{t.label}</span>
                  </button>
                ))}
              </div>
            </div>

            <div className="question-block">
              <label className="q-title">
                Biasanya AI tersebut kamu pakai untuk apa saja?{' '}
                <span className="sub-hint">({tujuan.length} dipilih — boleh pilih beberapa)</span>
              </label>
              <div className="chip-grid">
                {DAFTAR_TUJUAN.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => toggleItem(tujuan, setTujuan, item.id)}
                    className={`choice-chip ${tujuan.includes(item.id) ? 'selected' : ''}`}
                  >
                    <span>{item.label}</span>
                  </button>
                ))}
              </div>
            </div>

            <div className="grid-3">
              <div className="form-group">
                <label className="q-title">Frekuensi Pakai AI</label>
                <select
                  value={frekuensi}
                  onChange={(e) => setFrekuensi(e.target.value)}
                  className="input-field"
                >
                  <option value="Setiap hari">Setiap hari</option>
                  <option value="Sering (3-5 kali/minggu)">Sering (3–5x seminggu)</option>
                  <option value="Kadang-kadang (1-2 kali/minggu)">Kadang (1–2x seminggu)</option>
                  <option value="Jarang (1-2 kali/bulan)">Jarang (1–2x sebulan)</option>
                </select>
              </div>

              <div className="form-group">
                <label className="q-title">Durasi Rata-rata Sekali Pakai</label>
                <select
                  value={durasi}
                  onChange={(e) => setDurasi(e.target.value)}
                  className="input-field"
                >
                  <option value="< 30 menit">Kurang dari 30 menit</option>
                  <option value="30 menit - 1 jam">30 menit – 1 jam</option>
                  <option value="1 - 2 jam">1 – 2 jam</option>
                  <option value="> 2 jam">Lebih dari 2 jam</option>
                </select>
              </div>

              <div className="form-group">
                <label className="q-title">Sudah Berapa Lama Mengenal AI?</label>
                <select
                  value={lama}
                  onChange={(e) => setLama(e.target.value)}
                  className="input-field"
                >
                  <option value="< 3 bulan">Kurang dari 3 bulan</option>
                  <option value="3 - 6 bulan">3 – 6 bulan</option>
                  <option value="6 bulan - 1 tahun">6 bulan – 1 tahun</option>
                  <option value="> 1 tahun">Lebih dari 1 tahun</option>
                </select>
              </div>
            </div>

            <div className="question-block" style={{ marginBottom: 0 }}>
              <label className="q-title">Bagaimana gaya kamu memberikan instruksi (prompt) ke AI?</label>
              <div className="prompt-cards">
                {PILIHAN_PROMPT.map((p) => (
                  <div
                    key={p.value}
                    onClick={() => setPrompt(p.value)}
                    className={`prompt-card ${prompt === p.value ? 'active' : ''}`}
                  >
                    <div className="prompt-card-title">{p.title}</div>
                    <div className="prompt-card-desc">{p.desc}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* BAGIAN 3: 6 ATRIBUT KEBIASAAN & SIKAP BELAJAR (Q11 - Q16 LENGKAP) */}
          <div className="section-box">
            <div className="section-header-row">
              <div>
                <div className="section-title" style={{ marginBottom: '2px' }}>
                  3. Kebiasaan & Sikap Saat Belajar dengan AI
                </div>
                <p className="section-sub">
                  Pilih jawaban yang paling menggambarkan kebiasaan aslimu pada ke-6 indikator di
                  bawah ini:
                </p>
              </div>
              <span className="section-badge">6 Atribut</span>
            </div>

            <div className="habits-grid-2">
              {PERTANYAAN_SIKAP.map((item, idx) => (
                <div key={item.key} className="habit-card-compact">
                  <div className="habit-top">
                    <span className="habit-badge">
                      #{idx + 1} • {item.badge}
                    </span>
                  </div>
                  <div className="habit-question">{item.question}</div>
                  <div className="habit-hint">{item.hint}</div>
                  <div className="scale-pills-5">
                    {OPSI_SKALA.map((op) => (
                      <button
                        key={op.val}
                        type="button"
                        onClick={() => ubahSikap(item.key, op.val)}
                        className={`pill-5 ${sikap[item.key] === op.val ? 'active' : ''}`}
                      >
                        {op.label}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button type="submit" disabled={loading} className="submit-btn">
            {loading
              ? '⏳ Menganalisis 16 Atribut & Menyusun Saran...'
              : '✨ Analisis Efisiensi Belajarku & Berikan Saran'}
          </button>
        </form>

        {/* Error Notification */}
        {error && (
          <div className="result-box error">
            <h3>⚠️ Belum Bisa Menganalisis</h3>
            <p>{error}</p>
          </div>
        )}

        {/* HASIL ANALISIS & SARAN PERSONAL */}
        {prediction && (
          <div
            className={`result-box ${
              prediction.category === 'Tinggi' ? 'success-high' : 'warning-low'
            }`}
          >
            {/* 1. Banner Utama + Persona */}
            <div className="result-banner">
              <div className="result-banner-left">
                <span className="persona-tag">
                  🏷️ Tipe Belajar Kamu: {prediction.advice?.persona}
                </span>
                <h2 className="prediction-headline">
                  {prediction.category === 'Tinggi'
                    ? '🎉 Cara Belajarmu Sudah Efisien!'
                    : '💡 Cara Pakai AI Kamu Masih Perlu Dioptimalkan'}
                </h2>
                <p className="persona-summary">{prediction.advice?.summary}</p>
              </div>
              <div className="score-circle">
                <span className="score-num">{prediction.probability_high}%</span>
                <span className="score-label">Skor Efisiensi</span>
              </div>
            </div>

            {/* 2. Dua Kolom: Hal yang Sudah Bagus & Rekomendasi Personal */}
            <div className="advice-grid">
              <div className="advice-panel good-panel">
                <h3>✅ Hal yang Sudah Bagus dari Profilmu</h3>
                <ul className="strength-list">
                  {prediction.advice?.strengths?.map((s, idx) => (
                    <li key={idx}>{s}</li>
                  ))}
                </ul>
              </div>

              <div className="advice-panel tip-panel">
                <h3>🚀 Saran & Langkah Perbaikan Untukmu</h3>
                <div className="rec-list">
                  {prediction.advice?.recommendations?.map((rec, idx) => (
                    <div key={idx} className="rec-card">
                      <div className="rec-title">
                        {idx + 1}. {rec.judul}
                      </div>
                      <div className="rec-desc">{rec.saran}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* 3. Ringkasan Faktor Pendorong & Penghambat (Bahasa Awam) */}
            {prediction.top_factors && prediction.top_factors.length > 0 && (
              <div className="impact-summary-box">
                <h3>📌 5 Faktor Paling Berpengaruh dari Isianmu</h3>
                <div className="impact-chips">
                  {prediction.top_factors.map((f, i) => (
                    <div
                      key={i}
                      className={`impact-item ${
                        f.contribution >= 0 ? 'impact-pos' : 'impact-neg'
                      }`}
                    >
                      <span className="impact-icon">{f.contribution >= 0 ? '⬆️' : '⬇️'}</span>
                      <div>
                        <div className="impact-name">{f.feature_name}</div>
                        <div className="impact-status">
                          {f.contribution >= 0
                            ? 'Mendukung efisiensi belajar'
                            : 'Menurunkan skor efisiensi'}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 4. Toggle Detail Teknis Logistic Regression (Khusus Dosen / Penguji) */}
            <div className="tech-toggle-wrapper">
              <button
                type="button"
                onClick={() => setShowTechDetail(!showTechDetail)}
                className="btn-tech-toggle"
              >
                {showTechDetail
                  ? '🔼 Sembunyikan Detail Perhitungan Logistic Regression'
                  : '📊 Lihat Detail Perhitungan Logistic Regression (16 Atribut → 18 Fitur Model)'}
              </button>

              {showTechDetail && (
                <div className="tech-detail-box">
                  <div className="probabilities-section">
                    <h4>
                      Distribusi Probabilitas Sigmoid{' '}
                      {prediction.linear_score_z !== null &&
                        `(Skor Linear z = ${prediction.linear_score_z})`}
                    </h4>
                    <div className="prob-list">
                      {prediction.probabilities.map((prob, index) => (
                        <div key={index} className="prob-item">
                          <div className="prob-info">
                            <span className="prob-category">{prob.category}</span>
                            <span className="prob-percentage">{prob.percentage}%</span>
                          </div>
                          <div className="prob-bar-bg">
                            <div
                              className={`prob-bar-fill ${
                                prob.category.includes('Tinggi') ? 'fill-high' : 'fill-low'
                              }`}
                              style={{ width: `${prob.percentage}%` }}
                            ></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {prediction.all_factors && (
                    <div className="factors-table-wrap">
                      <h4>Kontribusi Seluruh Fitur pada Model Logistic Regression</h4>
                      <table className="factors-table">
                        <thead>
                          <tr>
                            <th>Atribut / Fitur</th>
                            <th>Koefisien (β)</th>
                            <th>Odds Ratio</th>
                            <th>Nilai Standar (x)</th>
                            <th>Kontribusi (β·x)</th>
                            <th>Arah</th>
                          </tr>
                        </thead>
                        <tbody>
                          {prediction.all_factors.map((f, i) => (
                            <tr key={i}>
                              <td>{f.feature_name}</td>
                              <td>{f.coefficient > 0 ? `+${f.coefficient}` : f.coefficient}</td>
                              <td>{f.odds_ratio}x</td>
                              <td>{f.standardized_val}</td>
                              <td>
                                <b>
                                  {f.contribution > 0 ? `+${f.contribution}` : f.contribution}
                                </b>
                              </td>
                              <td>
                                <span
                                  className={`badge-arah ${
                                    f.contribution >= 0 ? 'arah-pos' : 'arah-neg'
                                  }`}
                                >
                                  {f.direction}
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
