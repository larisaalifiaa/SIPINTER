"""
Melatih model sistem dari data kuesioner, dengan prosedur yang sama seperti notebook:
  1. Model acuan 19 fitur (termasuk jenis kelamin), dinilai dengan CV 10-fold      -> Bagian 12
  2. Model sistem 18 fitur (tanpa jenis kelamin), CV 10-fold      -> Bagian 16
  3. Tuning pada data latih (log-loss), evaluasi data uji, lalu latih pada seluruh data -> Bagian 16-18
  4. Uji kestabilan arah koefisien (bootstrap) -> dasar saran dan interpretasi        -> Bagian 15

Output:
  - model_efisiensi_belajar.pkl  : Pipeline (preprocessing + Logistic Regression) untuk 18 fitur sistem
  - model_info.json              : hyperparameter, metrik, koefisien, odds ratio, pembanding data

Cara menjalankan (dari folder backend):
    python train_model.py
"""
import json
import os
import sys

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from konfigurasi import (AMBANG, FITUR, FITUR_KANDIDAT, FITUR_SISTEM, FITUR_STABIL, ITEM_TARGET, KOL_NOMINAL, KOL_NUMERIK, KOL_ORDINAL, KOLOM,
                         LABEL_FITUR, URUTAN)

RANDOM_STATE = 42
FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(FOLDER, '..', 'data', 'kuisioner ML v2.xlsx')
FILE_MODEL = os.path.join(FOLDER, 'model_efisiensi_belajar.pkl')
FILE_INFO = os.path.join(FOLDER, 'model_info.json')
GRID = {'model__C': [0.01, 0.1, 0.5, 1, 5, 10], 'model__l1_ratio': [0.0, 1.0]}


def pecah(s):
    return [t.strip() for t in str(s).split(',') if t.strip()]


def muat_data(path=FILE_DATA):
    df = pd.read_excel(path)
    df.columns = KOLOM
    df['skor'] = df[ITEM_TARGET].mean(axis=1)
    df['n_tools'] = df['tools'].apply(pecah).str.len()
    df['n_guna'] = df['tujuan'].apply(pecah).str.len()
    return df[FITUR], (df['skor'] >= AMBANG).astype(int)


def buat_lr(C=1.0, l1_ratio=0.0):
    # scikit-learn >= 1.8 memakai l1_ratio; versi lama butuh penalty='elasticnet'
    baru = tuple(int(v) for v in sklearn.__version__.split('.')[:2]) >= (1, 8)
    extra = {} if baru else {'penalty': 'elasticnet'}
    return LogisticRegression(C=C, l1_ratio=l1_ratio, solver='saga', max_iter=10000, random_state=RANDOM_STATE, **extra)


def buat_model(cols, C=1.0, l1_ratio=0.0):
    """Pipeline preprocessing + Logistic Regression untuk daftar kolom tertentu."""
    tr = []
    o = [(c, u) for c, u in zip(KOL_ORDINAL, URUTAN) if c in cols]
    if o:
        tr.append(('ordinal', Pipeline([('enc', OrdinalEncoder(categories=[u for _, u in o])), ('sc', StandardScaler())]),
                   [c for c, _ in o]))
    nm = [c for c in KOL_NOMINAL if c in cols]
    if nm:
        tr.append(('nominal', OneHotEncoder(drop='first', handle_unknown='ignore', sparse_output=False), nm))
    nu = [c for c in KOL_NUMERIK if c in cols]
    if nu:
        tr.append(('numerik', StandardScaler(), nu))
    return Pipeline([('pre', ColumnTransformer(tr)), ('model', buat_lr(C, l1_ratio))])


def kolom_asal(nama):
    nama = nama.split('__', 1)[1]
    return nama.split('_', 1)[0] if nama.startswith(('jk_', 'prodi_', 'prompt_')) else nama


def fitur_stabil(model, Xa, ya, n_boot, seed):
    """Fitur kandidat yang arah koefisiennya sama pada >= 90% sampel bootstrap (notebook Bagian 16)."""
    Xa = Xa[FITUR_KANDIDAT]
    rng = np.random.default_rng(seed)
    pos, neg = [], []
    for _ in range(n_boot):
        i = rng.integers(0, len(Xa), len(Xa))
        m = clone(model).fit(Xa.iloc[i], ya.iloc[i]); c = m['model'].coef_[0]
        pos.append(c > 1e-6); neg.append(c < -1e-6)
    stabil = np.maximum(np.mean(pos, 0), np.mean(neg, 0)) >= 0.9
    terpilih = {kolom_asal(n) for n, s in zip(m['pre'].get_feature_names_out(), stabil) if s}
    return [k for k in FITUR_KANDIDAT if k in terpilih]


def metrik(y_true, prob):
    pred = (prob >= 0.5).astype(int)
    return {'accuracy': round(accuracy_score(y_true, pred), 3), 'precision': round(precision_score(y_true, pred, zero_division=0), 3),
            'recall': round(recall_score(y_true, pred), 3), 'f1': round(f1_score(y_true, pred), 3),
            'auc': round(roc_auc_score(y_true, prob), 3)}


def latih():
    print('[1/5] Membaca data ...')
    X, y = muat_data()
    print(f'      {len(X)} responden | Tinggi = {int(y.sum())}, Rendah = {int((1 - y).sum())}')
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    cv_dalam = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv10 = StratifiedKFold(n_splits=10, shuffle=True, random_state=RANDOM_STATE)

    print('[2/5] CV 10-fold: model acuan 19 fitur vs model sistem 18 fitur (tanpa jenis kelamin) ...')
    p16 = cross_val_predict(GridSearchCV(buat_model(FITUR), GRID, cv=cv_dalam, scoring='roc_auc'),
                            X, y, cv=cv10, method='predict_proba')[:, 1]
    # log-loss: sistem menampilkan persentase peluang, jadi ketepatan nilai peluang ikut dinilai
    p15 = cross_val_predict(GridSearchCV(buat_model(FITUR_SISTEM), GRID, cv=cv_dalam, scoring='neg_log_loss'),
                            X[FITUR_SISTEM], y, cv=cv10, method='predict_proba')[:, 1]
    m_cv, m_cv16 = metrik(y.to_numpy(), p15), metrik(y.to_numpy(), p16)
    print(f"      Sistem 18: acc {m_cv['accuracy']}, auc {m_cv['auc']} | acuan 19: acc {m_cv16['accuracy']}, auc {m_cv16['auc']}")

    print('[3/5] Tuning model sistem pada data latih dan evaluasi data uji ...')
    gs = GridSearchCV(buat_model(FITUR_SISTEM), GRID, cv=cv_dalam, scoring='neg_log_loss').fit(X_tr[FITUR_SISTEM], y_tr)
    C, l1 = gs.best_params_['model__C'], gs.best_params_['model__l1_ratio']
    m_uji = metrik(y_te.to_numpy(), gs.predict_proba(X_te[FITUR_SISTEM])[:, 1])
    print(f"      C = {C}, regularisasi = {'L1' if l1 == 1 else 'L2'} | data uji: acc {m_uji['accuracy']}, auc {m_uji['auc']}")

    print('[4/5] Uji kestabilan arah koefisien (200 bootstrap) ...')
    stabil = fitur_stabil(buat_model(FITUR_SISTEM, C, l1), X, y, n_boot=200, seed=RANDOM_STATE)
    print(f'      Fitur stabil: {stabil}')
    if stabil != FITUR_STABIL:
        print(f'      [PERINGATAN] Berbeda dengan FITUR_STABIL di konfigurasi.py: {FITUR_STABIL}')

    print('[5/5] Melatih model sistem pada seluruh data dan menyimpan ...')
    model = buat_model(FITUR_SISTEM, C, l1).fit(X[FITUR_SISTEM], y)
    faktor = []
    for n, b in zip(model['pre'].get_feature_names_out(), model['model'].coef_[0]):
        kol = kolom_asal(n)
        kat = n.split('__', 1)[1].split('_', 1)[1] if kol in KOL_NOMINAL else None
        faktor.append({'fitur': n, 'kolom': kol, 'label': LABEL_FITUR[kol] + (f' ({kat})' if kat else ''),
                       'koefisien': round(float(b), 4), 'odds_ratio': round(float(np.exp(b)), 3),
                       'stabil': kol in stabil})
    faktor.sort(key=lambda d: (not d['stabil'], -abs(d['koefisien'])))

    # Pembanding dari data asli: persentase efisiensi Tinggi per jawaban
    pembanding = {}
    for kol in ['k1', 'k4', 'k6', 'k8', 'frekuensi', 'n_tools']:
        nilai = X[kol].clip(upper=5) if kol == 'n_tools' else X[kol]
        tabel = pd.DataFrame({'v': nilai, 'y': y}).groupby('v')['y'].agg(['count', 'mean'])
        pembanding[kol] = {str(v): {'n': int(r['count']), 'persen_tinggi': round(float(r['mean']) * 100, 1)}
                           for v, r in tabel.iterrows()}

    joblib.dump(model, FILE_MODEL)
    info = {'model': 'Logistic Regression', 'C': C, 'regularisasi': 'L1' if l1 == 1 else 'L2',
            'intersep': round(float(model['model'].intercept_[0]), 4), 'fitur_sistem': FITUR_SISTEM,
            'fitur_stabil': stabil, 'jumlah_data': int(len(X)), 'jumlah_tinggi': int(y.sum()),
            'jumlah_rendah': int((1 - y).sum()), 'jumlah_uji': int(len(X_te)), 'ambang_skor': AMBANG,
            'metrik_uji': m_uji, 'metrik_cv': m_cv, 'metrik_cv_16_fitur': m_cv16,
            'faktor': faktor, 'pembanding': pembanding, 'versi_sklearn': sklearn.__version__}
    with open(FILE_INFO, 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(f'      Tersimpan: {os.path.basename(FILE_MODEL)} dan {os.path.basename(FILE_INFO)}')
    return model, info


if __name__ == '__main__':
    if not os.path.exists(FILE_DATA):
        sys.exit(f'File data tidak ditemukan: {FILE_DATA}')
    latih()
