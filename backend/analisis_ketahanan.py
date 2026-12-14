# Analisis ketahanan (Bagian III-D). Letakkan di folder backend/, jalankan: python analisis_ketahanan.py
# Diuji dengan scikit-learn 1.9.1
import sys, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from train_model import *
from sklearn.model_selection import cross_val_predict, StratifiedKFold, permutation_test_score
from sklearn.metrics import roc_auc_score as auc
from sklearn.ensemble import RandomForestClassifier as RF
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier as KNN
from sklearn.tree import DecisionTreeClassifier as DT
from sklearn.naive_bayes import GaussianNB

X, y = muat_data()
Xs = X[FITUR_SISTEM]

def mk(est=None, cols=FITUR_SISTEM):
    p = buat_model(cols, 0.1, 0.0)
    if est is not None:
        p.set_params(model=est)
    return p

E = {
    'LR': None,
    'NB': GaussianNB(),
    'RF': RF(n_estimators=200, max_depth=5, min_samples_leaf=3, random_state=42),
    'SVM': SVC(kernel='linear', C=0.1, probability=True, random_state=42),
    'KNN': KNN(15),
    'DT': DT(max_depth=3, min_samples_leaf=10, random_state=42),
}

def oof(p, cols, s, yy=y):
    return cross_val_predict(p, X[cols], yy, cv=StratifiedKFold(10, shuffle=True, random_state=s), method='predict_proba')[:, 1]

for seeds in (range(20), range(42, 62)):
    print('seeds', seeds)
    for n, e in E.items():
        a = [auc(y, oof(mk(e), FITUR_SISTEM, s)) for s in seeds]
        print(n, round(np.mean(a), 3), round(np.std(a), 3))

P = {n: oof(mk(e), FITUR_SISTEM, 42) for n, e in E.items()}
rng = np.random.default_rng(42)
idx = [rng.integers(0, 168, 168) for _ in range(2000)]
yv = y.to_numpy()
for n in E:
    d = [auc(yv[i], P['LR'][i]) - auc(yv[i], P[n][i]) for i in idx]
    print('seed42', n, round(auc(y, P[n]), 3), 'delta', round(auc(y, P['LR']) - auc(y, P[n]), 3), np.percentile(d, [2.5, 97.5]).round(3))

grp = {
    'demo': ['prodi', 'semester', 'ipk'],
    'pakai': ['frekuensi', 'durasi', 'lama', 'prompt', 'n_tools', 'n_guna', 'q11'],
    'K': ['k%d' % i for i in range(1, 9)],
    'all': FITUR_SISTEM,
}
for n, c in grp.items():
    a = [auc(y, oof(mk(None, c), c, s)) for s in range(20)]
    print('abl', n, round(np.mean(a), 3), round(np.std(a), 3))

s, perm, p = permutation_test_score(mk(), Xs, y, cv=StratifiedKFold(10, shuffle=True, random_state=42), scoring='roc_auc', n_permutations=1000, random_state=42, n_jobs=-1)
print('perm', round(s, 3), round(perm.mean(), 3), round(p, 4))

skor = pd.read_excel(FILE_DATA)
skor.columns = KOLOM
skor = skor[ITEM_TARGET].mean(axis=1)
for t in [3.857, 4.0, 4.143, 4.25]:
    yy = (skor >= t - 0.001).astype(int)
    a = [auc(yy, oof(mk(), FITUR_SISTEM, k, yy)) for k in range(20)]
    print('thr', t, int(yy.sum()), round(np.mean(a), 3))

q = P['LR']
near = ((skor >= 3.7) & (skor <= 4.15)).to_numpy()
ok = (q >= 0.5) == yv
print('err', near.sum(), round(ok[near].mean(), 4), round(ok[~near].mean(), 4))
b = pd.qcut(q, 5, labels=False)
print('calib', [(round(float(q[b == i].mean()), 2), round(float(yv[b == i].mean()), 2)) for i in range(5)])
