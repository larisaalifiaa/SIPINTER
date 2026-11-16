import os
import zipfile
import xml.etree.ElementTree as ET
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler


def read_xlsx_stdlib(path):
    ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path, 'r') as z:
        shared_strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall('main:si', ns):
                texts = [t.text or '' for t in si.findall('.//main:t', ns)]
                shared_strings.append(''.join(texts))
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        rows = []
        for row_el in sheet.findall('.//main:sheetData/main:row', ns):
            row_dict = {}
            for c in row_el.findall('main:c', ns):
                ref = c.attrib.get('r', '')
                col_letters = ''.join(ch for ch in ref if ch.isalpha())
                col_idx = 0
                for ch in col_letters:
                    col_idx = col_idx * 26 + (ord(ch.upper()) - ord('A') + 1)
                col_idx -= 1
                t = c.attrib.get('t')
                v_el = c.find('main:v', ns)
                is_el = c.find('main:is', ns)
                val = None
                if t == 's' and v_el is not None and v_el.text is not None:
                    val = shared_strings[int(v_el.text)]
                elif t == 'inlineStr' and is_el is not None:
                    val = ''.join(x.text or '' for x in is_el.findall('.//main:t', ns))
                elif v_el is not None and v_el.text is not None:
                    txt = v_el.text
                    try:
                        fval = float(txt)
                        val = int(fval) if fval.is_integer() else fval
                    except ValueError:
                        val = txt
                row_dict[col_idx] = val
            if row_dict:
                rows.append([row_dict.get(i, None) for i in range(24)])
        header = rows[0]
        data = rows[1:]
        return pd.DataFrame(data, columns=header)


if __name__ == '__main__':
    RANDOM_STATE = 42
    np.random.seed(RANDOM_STATE)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    tb_dir = os.path.abspath(os.path.join(base_dir, '..', '..'))
    excel_path = os.path.join(tb_dir, "Kuesioner Penggunaan AI Tools Mahasiswa FTI (Baru) (Responses).xlsx")

    df = read_xlsx_stdlib(excel_path).dropna(how='all').reset_index(drop=True)
    df.columns = [
        'timestamp', 'jk', 'prodi', 'semester', 'ipk', 'tools', 'frekuensi',
        'durasi', 'lama', 'tujuan', 'prompt', 'q11', 'q12', 'q13', 'q14',
        'q15', 'q16', 'q17', 'q18', 'q19', 'q20', 'q21', 'q22', 'q23'
    ]

    for col in ['jk', 'prodi', 'semester', 'ipk', 'tools', 'frekuensi', 'durasi', 'lama', 'tujuan', 'prompt']:
        df[col] = df[col].astype(str).str.replace('\u2013', '-', regex=False).str.strip()
    df['semester'] = df['semester'].replace({'Semester 1-2': 'Semester 3-4'})

    for q in [f'q{i}' for i in range(11, 24)]:
        df[q] = pd.to_numeric(df[q])

    item_target = ['q17', 'q18', 'q19', 'q20', 'q21', 'q22', 'q23']
    df['skor'] = df[item_target].mean(axis=1)
    y = (df['skor'] >= 4).astype(int)

    pecah = lambda s: [t.strip() for t in str(s).split(',') if t.strip()]
    df['n_tools'] = df['tools'].apply(pecah).str.len()
    df['n_guna'] = df['tujuan'].apply(pecah).str.len()

    kol_personal = ['jk', 'prodi', 'semester', 'ipk']
    kol_pola = ['frekuensi', 'durasi', 'lama', 'prompt', 'n_tools', 'n_guna']
    kol_sikap = ['q11', 'q12', 'q13', 'q14', 'q15', 'q16']
    X = df[kol_personal + kol_pola + kol_sikap]

    kol_ordinal = ['semester', 'ipk', 'frekuensi', 'durasi', 'lama']
    urutan = [
        ['Semester 3-4', 'Semester 5-6', 'Semester 7-8'],
        ['2.50 - 2.75', '2.75 - 3.00', '3.01 - 3.50', '3.51 - 4.00'],
        ['Jarang (1-2 kali/bulan)', 'Kadang-kadang (1-2 kali/minggu)', 'Sering (3-5 kali/minggu)', 'Setiap hari'],
        ['< 30 menit', '30 menit - 1 jam', '1 - 2 jam', '> 2 jam'],
        ['< 3 bulan', '3 - 6 bulan', '6 bulan - 1 tahun', '> 1 tahun']
    ]
    kol_nominal = ['jk', 'prodi', 'prompt']
    kol_numerik = kol_sikap + ['n_tools', 'n_guna']

    preprocessor = ColumnTransformer([
        ('ordinal', Pipeline([('enc', OrdinalEncoder(categories=urutan)), ('sc', StandardScaler())]), kol_ordinal),
        ('nominal', OneHotEncoder(drop='first', handle_unknown='ignore', sparse_output=False), kol_nominal),
        ('numerik', StandardScaler(), kol_numerik)
    ])

    def buat_model(clf):
        return Pipeline([('pre', clone(preprocessor)), ('model', clf)])

    SKLEARN_BARU = tuple(int(v) for v in sklearn.__version__.split('.')[:2]) >= (1, 8)
    def buat_lr(C=1.0, l1_ratio=0.0):
        extra = {} if SKLEARN_BARU else {'penalty': 'elasticnet'}
        return LogisticRegression(C=C, l1_ratio=l1_ratio, solver='saga', max_iter=10000, random_state=RANDOM_STATE, **extra)

    cv_dalam = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    grid_lr = {'model__C': [0.01, 0.1, 0.5, 1, 5, 10], 'model__l1_ratio': [0.0, 1.0]}

    gs_semua = GridSearchCV(buat_model(buat_lr()), grid_lr, cv=cv_dalam, scoring='roc_auc').fit(X, y)
    model_semua = gs_semua.best_estimator_

    out_path = os.path.join(base_dir, "model_efisiensi_belajar.joblib")
    joblib.dump(model_semua, out_path)
    print("Model berhasil disimpan ke:", out_path)
