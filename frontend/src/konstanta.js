/* Konstanta, data contoh, dan fungsi bantu tampilan SIPINTER. */
import {
  ListChecks, User, Bot, Brain, Copy, Compass, Search, Zap, Sprout, BookOpenCheck, BookOpen, RefreshCw, CalendarClock, PenLine, MessageCircleQuestionMark,
} from 'lucide-react';

// URL API Flask Backend
export const apiUrl = 'http://127.0.0.1:5000';

export const FORM_KOSONG = {
  prodi: '', semester: '', ipk: '', tools: [], frekuensi: '', durasi: '', lama: '', tujuan: [], prompt: '',
  q11: null, k1: null, k2: '', k3: '', k4: null, k5: '', k6: null, k7: null, k8: '',
};
export const PROMPT_SINGKAT = 'Prompt singkat (1-2 kalimat)';
export const PROMPT_RINCI = 'Prompt rinci dengan konteks, peran AI, dan format output yang diinginkan';
export const PROMPT_COPAS = 'Langsung copy-paste soal/tugas tanpa modifikasi';

// Kuesioner dibagi menjadi 3 langkah agar tidak terasa panjang
export const LANGKAH = [
  { judul: 'Tentang kamu', sub: 'Profil akademik', ikon: User, soal: ['prodi', 'semester', 'ipk'] },
  { judul: 'Cara kamu memakai AI', sub: 'Tools, frekuensi, dan tujuan', ikon: Bot, soal: ['tools', 'frekuensi', 'durasi', 'lama', 'tujuan', 'prompt'] },
  { judul: 'Cara kamu belajar dengan AI', sub: 'Kebiasaan konkret saat memakai AI', ikon: Brain, soal: ['k1', 'k2', 'k3', 'q11', 'k4', 'k5', 'k6', 'k7', 'k8'] },
];
export const URUTAN_SOAL = LANGKAH.flatMap((l) => l.soal);
export const JUMLAH_SOAL = URUTAN_SOAL.length;
export const terisi = (v) => (Array.isArray(v) ? v.length > 0 : Boolean(v));

export const CONTOH = {
  tinggi: { label: 'Contoh: rutin & kritis', data: {
    prodi: 'Informatika', semester: 'Semester 5-6', ipk: '3.51 - 4.00', tools: ['ChatGPT', 'Claude', 'Google Gemini'],
    frekuensi: 'Setiap hari', durasi: '1 - 2 jam', lama: '> 1 tahun',
    tujuan: ['Memahami konsep teori yang sulit', 'Membantu coding/debugging/analisis logika', 'Mencari referensi/riset materi', 'Merangkum/menyederhanakan materi'],
    prompt: PROMPT_RINCI, q11: 4, k1: 4, k2: 'Meminta penjelasan langkah/cara', k3: '3 kali atau lebih', k4: 4,
    k5: 'Ditulis ulang dengan bahasa sendiri', k6: 4, k7: 4, k8: 'Rutin terjadwal untuk belajar' } },
  sedang: { label: 'Contoh: cukup aktif', data: {
    prodi: 'Sistem Informasi', semester: 'Semester 5-6', ipk: '3.01 - 3.50', tools: ['ChatGPT', 'Claude'],
    frekuensi: 'Sering (3-5 kali/minggu)', durasi: '30 menit - 1 jam', lama: '6 bulan - 1 tahun',
    tujuan: ['Mengerjakan tugas kuliah', 'Membantu coding/debugging/analisis logika', 'Brainstorming ide'],
    prompt: PROMPT_SINGKAT, q11: 3, k1: 3, k2: 'Campuran jawaban dan penjelasan', k3: '1-2 kali', k4: 3,
    k5: 'Diedit sedikit', k6: 2, k7: 3, k8: 'Saat ada tugas' } },
  rendah: { label: 'Contoh: jarang memakai AI', data: {
    prodi: 'Teknik Komputer', semester: 'Semester 3-4', ipk: '2.75 - 3.00', tools: ['ChatGPT'],
    frekuensi: 'Jarang (1-2 kali/bulan)', durasi: '< 30 menit', lama: '< 3 bulan', tujuan: ['Mengerjakan tugas kuliah'],
    prompt: PROMPT_COPAS, q11: 2, k1: 2, k2: 'Meminta jawaban/hasil jadi', k3: 'Tidak pernah (langsung pakai jawaban pertama)', k4: 2,
    k5: 'Copy-paste langsung', k6: 1, k7: 1, k8: 'Hanya saat mendekati deadline' } },
};
export const SUB_PROMPT = {
  [PROMPT_COPAS]: ['Copy-paste soal', 'langsung tanpa modifikasi'],
  [PROMPT_SINGKAT]: ['Prompt singkat', '1–2 kalimat'],
  [PROMPT_RINCI]: ['Prompt rinci', 'ada konteks, peran AI, dan format output'],
};
export const SUB_FREK = {
  'Jarang (1-2 kali/bulan)': ['Jarang', '1–2× sebulan'],
  'Kadang-kadang (1-2 kali/minggu)': ['Kadang-kadang', '1–2× seminggu'],
  'Sering (3-5 kali/minggu)': ['Sering', '3–5× seminggu'],
  'Setiap hari': ['Setiap hari', 'hampir tiap belajar'],
};

export const fmt = (v, d = 1) => Number(v).toFixed(d).replace('.', ',');

/* ---------- komponen kecil ---------- */

export const IKON_SARAN = { k5: PenLine, k2: MessageCircleQuestionMark, k1: Brain, k4: BookOpenCheck, k6: ListChecks, k7: BookOpen, k3: RefreshCw, k8: CalendarClock };
export const IKON_TIPE = { copy: Copy, compass: Compass, search: Search, zap: Zap, sprout: Sprout };
export const bersih = (t) => String(t).replace(/^\d - /, '');
export const santai = (t) => { const x = bersih(t).replace(/\s*\(.*\)\s*$/, ''); return x.charAt(0).toLowerCase() + x.slice(1); };
export const sekitar = (p) => (p < 1 ? 'di bawah 1%' : p > 99 ? 'di atas 99%' : p >= 45 && p <= 55 ? `${p.toFixed(1).replace('.', ',')}%` : `${Math.round(p)}%`);
export const keAtas = () => window.scrollTo({ top: 0, behavior: 'smooth' });

/* ---------- aplikasi ---------- */
