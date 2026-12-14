/* Komponen kecil untuk form pertanyaan. */
import {
  CircleCheck,
} from 'lucide-react';

export function Soal({ no, judul, bantuan, selesai, belum, children }) {
  return (
    <div className={`soal ${selesai ? 'selesai' : ''} ${belum ? 'belum' : ''}`} id={`soal-${no}`}>
      <div className="soal-no">{selesai ? <CircleCheck size={18} /> : no}</div>
      <div className="soal-isi">
        <div className="soal-judul">{judul}</div>
        {bantuan && <div className="soal-bantuan">{bantuan}</div>}
        <div className="soal-input">{children}</div>
        {belum && <div className="soal-wajib">Pertanyaan ini belum dijawab.</div>}
      </div>
    </div>
  );
}

export function Segmen({ pilihan, nilai, onPilih, label = (x) => x }) {
  return (
    <div className="segmen" style={{ gridTemplateColumns: `repeat(${pilihan.length}, 1fr)` }}>
      {pilihan.map((p) => (
        <button type="button" key={p} className={nilai === p ? 'aktif' : ''} onClick={() => onPilih(p)}>{label(p)}</button>
      ))}
    </div>
  );
}

export function Skala({ nilai, onPilih, skala }) {
  return (
    <div className="skala">
      {[1, 2, 3, 4, 5].map((v) => (
        <button type="button" key={v} className={nilai === v ? 'aktif' : ''} onClick={() => onPilih(v)}>
          <b>{v}</b><span>{skala[v]}</span>
        </button>
      ))}
    </div>
  );
}
