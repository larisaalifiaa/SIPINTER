/* Halaman hasil: tipe belajar, gambaran kebiasaan, kekuatan, langkah, dan detail perhitungan. */
import React, { useState } from 'react';
import {
  Sparkles, RotateCcw, ChartColumn, CircleCheck, Lightbulb, ChevronDown, Calculator, Info, ArrowRight, TrendingDown, Target, PencilLine, ClipboardList, House, Users, UserRound, Activity, Award, CircleDot, Download,
} from 'lucide-react';
import { JUMLAH_SOAL, IKON_SARAN, IKON_TIPE, bersih, santai, sekitar, fmt } from './konstanta';

export default function HalamanHasil({ prediction, M, onUbah, onUlang, onBeranda }) {
  const [bukaDetail, setBukaDetail] = useState(false);
  const [bukaJawaban, setBukaJawaban] = useState(false);
  const [bukaFaktorLain, setBukaFaktorLain] = useState(false);
  const [bukaAnalisis, setBukaAnalisis] = useState(false);
  const [bukaPembanding, setBukaPembanding] = useState(false);
  const [bukaDetailSemua, setBukaDetailSemua] = useState(false);
  const tinggi = prediction.prediction === 'Tinggi';
  const st = prediction.status;
  const maxK = prediction ? Math.max(...prediction.faktor.map((f) => Math.abs(f.kontribusi)), 0.01) : 1;
  const faktorUtama = prediction ? prediction.faktor.filter((f) => f.stabil) : [];
  const faktorLain = prediction ? prediction.faktor.filter((f) => !f.stabil) : [];

  const barisFaktor = (f) => (
    <li key={f.kolom}>
      <div className="faktor-nama">
        <span>{f.label}</span>
        <small>{bersih(f.nilai)}</small>
      </div>
      <div className="batang">
        <div className="sumbu" />
        <div className={`isi ${f.kontribusi >= 0 ? 'plus' : 'minus'}`}
          style={{ width: `${(Math.abs(f.kontribusi) / maxK) * 50}%`, [f.kontribusi >= 0 ? 'left' : 'right']: '50%' }} />
      </div>
      <div className={`faktor-nilai ${f.kontribusi >= 0 ? 'plus' : 'minus'}`}>{f.kontribusi >= 0 ? '+' : '−'}{fmt(Math.abs(f.kontribusi), 2)}</div>
    </li>
  );

    const tp = prediction.tipe;
    const IkonTipe = IKON_TIPE[tp.ikon] || Sparkles;
    const pTinggi = prediction.probabilitas.Tinggi;
    const kekuatanSemua = prediction.kekuatan.length > 0 ? prediction.kekuatan : tp.kekuatan;
    return (
    <main className="halaman-hasil">
      <div className="hs-wrap">
        <div className="cetak-kepala">
          <b>SIPINTER</b> · Hasil cek belajar dengan AI · {new Date().toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })}
        </div>
        <div className="tp-atas">
          <span className="label-kecil">Hasil cek belajarmu</span>
          <div className="hasil-aksi">
            <button className="btn-kedua" onClick={onUbah}><PencilLine size={15} /> Ubah jawaban</button>
            <button className="btn-kedua" onClick={onUlang}><RotateCcw size={15} /> Isi ulang</button>
            <button className="btn-kedua" onClick={() => window.print()}><Download size={15} /> Simpan hasil</button>
          </div>
        </div>

        <section className={`tp-hero w-${tp.warna}`}>
          <div className="tp-ikon"><IkonTipe size={42} strokeWidth={1.8} /></div>
          <div className="tp-kecil">Tipe belajarmu dengan AI</div>
          <h1>{tp.nama}</h1>
          <p className="tp-tagline">{tp.tagline}</p>
          <div className={`tp-status ${st.kode}`}>
            {st.kode === 'ok' ? <CircleCheck size={16} /> : st.kode === 'batas' ? <CircleDot size={16} /> : <TrendingDown size={16} />}
            {st.teks}
            <span>· peluang efisien sekitar {sekitar(pTinggi)}</span>
          </div>
        </section>

        <section className="hs-blok">
          <div className="hs-judul"><h2><span className="hs-ikon"><UserRound size={18} /></span>Tentang tipemu</h2></div>
          <div className="tm-kartu"><p className="tp-desk">{tp.deskripsi}</p></div>
        </section>

        <section className="hs-blok">
          <div className="hs-judul"><h2><span className="hs-ikon"><Activity size={18} /></span>Gambaran kebiasaanmu</h2><p>Dilihat dari jawabanmu, begini kecenderunganmu saat belajar dengan AI.</p></div>
          <div className="tm-kartu tp-dimensi">
            {prediction.dimensi.map((d) => (
              <div className="dm" key={d.kanan}>
                <div className="dm-judul">{d.persen}% {d.dominan}</div>
                <div className={`dm-bar w-${tp.warna}`}>
                  <span className={`dm-lbl ${d.dominan === d.kiri ? 'aktif' : ''}`}>{d.kiri}<em>{100 - d.nilai}%</em></span>
                  <div className="dm-track">
                    <div className={`dm-kiri ${d.dominan === d.kiri ? 'aktif' : ''}`} style={{ width: `${100 - d.nilai}%` }} />
                    <div className={`dm-kanan ${d.dominan === d.kanan ? 'aktif' : ''}`} style={{ width: `${d.nilai}%` }} />
                  </div>
                  <span className={`dm-lbl kanan ${d.dominan === d.kanan ? 'aktif' : ''}`}><em>{d.nilai}%</em>{d.kanan}</span>
                </div>
                <p>{d.keterangan}</p>
              </div>
            ))}
          </div>
        </section>

        {kekuatanSemua.length > 0 && (
          <section className="hs-blok">
            <div className="hs-judul"><h2><span className="hs-ikon hijau"><Award size={18} /></span>Kekuatanmu</h2></div>
            <ul className="hs-baik">{kekuatanSemua.map((k, i) => <li key={i}><CircleCheck size={17} />{k}</li>)}</ul>
          </section>
        )}

        <section className="hs-blok">
          <div className="hs-judul">
            <h2><span className="hs-ikon kuning"><Lightbulb size={18} /></span>Langkah yang bisa kamu coba</h2>
            {prediction.rekomendasi.length > 0
              ? <p>Tidak perlu sekaligus. Mulai dari nomor 1 dulu.</p>
              : <p>Kebiasaanmu sudah bagus. Tidak ada yang perlu diubah, tinggal dipertahankan.</p>}
          </div>
          {prediction.rekomendasi.map((r, i) => (
            <article className="sr" key={r.kolom}>
              <div className="sr-head"><span className="sr-ikon">{(() => { const I = IKON_SARAN[r.kolom] || Lightbulb; return <I size={20} />; })()}</span><div><small>Langkah {i + 1}</small><h3>{r.judul}</h3></div></div>
              <p className="sr-teks">{r.saran}</p>
              <p className="sr-target"><span>Sekarang: <b>{santai(r.dari)}</b></span><ArrowRight size={15} /><span>Target berikutnya: <b className="ke">{santai(r.ke)}</b></span></p>
              {r.bukti && <p className="sr-bukti"><Users size={14} /><span>{r.bukti.kalimat}</span></p>}
            </article>
          ))}
          {prediction.peluang_jika_semua_saran !== null && (
            <div className="hs-gabungan">
              <Target size={18} />
              <div>
                <p>Kalau langkah-langkah di atas kamu jalankan, peluang belajarmu efisien bisa naik dari sekitar <b>{sekitar(pTinggi)}</b> ke <b>{sekitar(prediction.peluang_jika_semua_saran)}</b>.</p>
                {prediction.peluang_jika_sering !== null && (
                  <p className="hs-jauh">Kalau nanti semua kebiasaan ini sudah jadi kebiasaanmu (level <i>sering</i>), peluangmu bisa sampai sekitar <b>{sekitar(prediction.peluang_jika_sering)}</b>. Mulai dari perubahan kecil dulu.</p>
                )}
              </div>
            </div>
          )}
        </section>

        <section className="hs-blok">
          <div className="kartu detail">
            <button type="button" className="detail-toggle" onClick={() => setBukaDetailSemua(!bukaDetailSemua)}>
              <span><Calculator size={16} /> Lihat detail perhitungan</span>
              <ChevronDown size={16} className={bukaDetailSemua ? 'putar180' : ''} />
            </button>
          </div>
          {bukaDetailSemua && (
            <div className="tp-detail">
          <div className="kartu detail">
            <button type="button" className="detail-toggle" onClick={() => setBukaAnalisis(!bukaAnalisis)}>
              <span><ChartColumn size={16} /> Faktor yang paling berpengaruh</span>
              <ChevronDown size={16} className={bukaAnalisis ? 'putar180' : ''} />
            </button>
            {bukaAnalisis && (
              <div className="detail-isi">
                <p className="kecil">Hijau berarti kebiasaan itu mendukung hasilmu, merah berarti menurunkan.</p>
                <ul className="faktor">{faktorUtama.map(barisFaktor)}</ul>
                {faktorLain.length > 0 && (
                  <>
                    <button type="button" className="toggle-lain" onClick={() => setBukaFaktorLain(!bukaFaktorLain)}>
                      {bukaFaktorLain ? 'Sembunyikan' : 'Lihat'} {faktorLain.length} faktor lain
                      <ChevronDown size={15} className={bukaFaktorLain ? 'putar180' : ''} />
                    </button>
                    {bukaFaktorLain && (
                      <>
                        <p className="kecil" style={{ marginTop: '.7rem' }}>Faktor ini ikut dihitung, tetapi pengaruhnya tidak konsisten saat diuji ulang, jadi tidak dipakai untuk saran.</p>
                        <ul className="faktor lain">{faktorLain.map(barisFaktor)}</ul>
                      </>
                    )}
                  </>
                )}
              </div>
            )}
          </div>
          <div className="kartu detail">
            <button type="button" className="detail-toggle" onClick={() => setBukaPembanding(!bukaPembanding)}>
              <span><Users size={16} /> Dibanding mahasiswa lain</span>
              <ChevronDown size={16} className={bukaPembanding ? 'putar180' : ''} />
            </button>
            {bukaPembanding && (
              <div className="detail-isi">
                <p className="kecil">Dari mahasiswa yang jawabannya sama denganmu, berapa persen yang belajarnya efisien.</p>
                <ul className="pembanding">
                  {prediction.pembanding.map((p) => (
                    <li key={p.kolom}>
                      <div className="pb-teks"><span>{p.label}</span><small>Jawabanmu: {bersih(p.nilai)}</small></div>
                      <div className="pb-bar"><div style={{ width: `${p.persen_tinggi}%` }} /></div>
                      <b>{fmt(p.persen_tinggi, 0)}%</b>
                    </li>
                  ))}
                </ul>
                <p className="kecil">Rata-rata seluruh mahasiswa: {fmt((M.jumlah_tinggi / M.jumlah_data) * 100, 0)}% belajarnya efisien.</p>
              </div>
            )}
          </div>
          <div className="kartu detail">
            <button type="button" className="detail-toggle" onClick={() => setBukaJawaban(!bukaJawaban)}>
              <span><ClipboardList size={16} /> Ringkasan jawabanmu</span>
              <ChevronDown size={16} className={bukaJawaban ? 'putar180' : ''} />
            </button>
            {bukaJawaban && (
              <div className="detail-isi">
                <table>
                  <tbody>
                    {URUTAN_SOAL.map((k, i) => (
                      <tr key={k}><td>{i + 1}. {T[k].replace(' (boleh pilih lebih dari satu)', '')}</td>
                        <td><b>{Array.isArray(form[k]) ? form[k].join(', ') : prediction.input[k] ?? form[k]}</b></td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
          <div className="kartu detail">
            <button type="button" className="detail-toggle" onClick={() => setBukaDetail(!bukaDetail)}>
              <span><Calculator size={16} /> Cara sistem menghitung</span>
              <ChevronDown size={16} className={bukaDetail ? 'putar180' : ''} />
            </button>
            {bukaDetail && (
              <div className="detail-isi">
                <table>
                  <thead><tr><th>Fitur</th><th>Koefisien (b)</th><th>Nilai x</th><th>b × x</th></tr></thead>
                  <tbody>
                    <tr><td>Intersep (b₀)</td><td colSpan="2"></td><td>{prediction.perhitungan.intersep.toFixed(4)}</td></tr>
                    {prediction.perhitungan.rincian.map((r) => (
                      <tr key={r.fitur}><td>{r.fitur}</td><td>{r.koefisien.toFixed(4)}</td><td>{r.x.toFixed(4)}</td><td>{r.kontribusi.toFixed(4)}</td></tr>
                    ))}
                    <tr className="total"><td>z = b₀ + Σ(b × x)</td><td colSpan="2"></td><td>{prediction.perhitungan.z.toFixed(4)}</td></tr>
                  </tbody>
                </table>
                <p>P(Tinggi) = 1 / (1 + e<sup>−z</sup>) = <b>{prediction.perhitungan.sigmoid.toFixed(4)}</b> → karena P {prediction.perhitungan.sigmoid >= 0.5 ? '≥' : '<'} 0,5, diprediksi <b>{prediction.prediction}</b>.</p>
                <p className="kecil">x adalah nilai jawaban setelah diubah menjadi angka dan distandardisasi (rata-rata 0, simpangan baku 1).</p>
              </div>
            )}
          </div>
            </div>
          )}
        </section>

        <p className="hs-catatan"><Info size={14} /> Hasil ini perkiraan dari pola kebiasaan 168 mahasiswa, bukan penilaian pasti.</p>
        <div className="hasil-bawah">
          <button className="btn-kedua" onClick={onBeranda}><House size={15} /> Kembali ke beranda</button>
        </div>
      </div>
    </main>
  );
}
