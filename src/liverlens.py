"""LiverLens ortak modülü: veri temeli ve değerlendirme protokolü (iki üye için aynı)."""
from pathlib import Path
import time

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, f1_score,
                             mutual_info_score, roc_auc_score)
from sklearn.model_selection import (GridSearchCV, RandomizedSearchCV,
                                     StratifiedKFold, cross_validate,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
TEST_SIZE = 0.20
N_FOLDS = 5
CV_ROWS = 100_000      # ÇD ve ayar için eğitim kümesinden katmanlı alt örneklem

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "smoking_driking_dataset_Ver01.csv"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
TARGET = "DRK_YN"

SCORING = {"roc_auc": "roc_auc", "pr_auc": "average_precision",
           "f1": "f1", "accuracy": "accuracy"}
METRIC_TR = {"roc_auc": "ROC-AUC", "pr_auc": "PR-AUC", "f1": "F1 (Y)", "accuracy": "Doğruluk"}

LOG_COLS = ["BLDS", "triglyceride", "serum_creatinine", "SGOT_AST", "SGOT_ALT", "gamma_GTP"]


def load_data():
    """CSV'yi okur, birebir tekrar eden satırları çıkarır, hedefi 0/1 yapar."""
    df = pd.read_csv(DATA).drop_duplicates().reset_index(drop=True)
    y = (df.pop(TARGET) == "Y").astype(int)
    return df, y


def split_data(X, y):
    """Tek ve ortak katmanlı %80/%20 bölme."""
    return train_test_split(X, y, test_size=TEST_SIZE, stratify=y, random_state=SEED)


def cv_sample(X_train, y_train, n=CV_ROWS):
    """Eğitim kümesinden, iki üyenin de kullandığı katmanlı alt örneklem."""
    Xs, _, ys, _ = train_test_split(X_train, y_train, train_size=n,
                                    stratify=y_train, random_state=SEED)
    return Xs, ys


def make_cv():
    return StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)


class CleanAndDerive(TransformerMixin, BaseEstimator):
    """Satır bazlı temizlik ve öznitelik türetme. Veriden parametre öğrenmez.

    - waistline = 999 ve sight = 9.9 ölçüm değil koddur: eksik değere çevrilir.
    - 9.9 (görme yok) bilgisi `blind_any` bayrağında korunur.
    - Çarpık laboratuvar değerlerine log1p uygulanır; satır silinmez.
    """

    def fit(self, X, y=None):
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        d = X.copy()
        sight = d[["sight_left", "sight_right"]]
        d["blind_any"] = (sight >= 9.9).any(axis=1).astype(float)
        d[["sight_left", "sight_right"]] = sight.mask(sight >= 9.9)
        d["waistline"] = d["waistline"].mask(d["waistline"] >= 999)
        d["male"] = (d.pop("sex") == "Male").astype(float)
        d["hear_left"] = d["hear_left"] - 1
        d["hear_right"] = d["hear_right"] - 1
        # Türetilen öznitelikler
        d["bmi"] = d["weight"] / (d["height"] / 100) ** 2
        d["waist_height"] = d["waistline"] / d["height"]
        d["pulse_pressure"] = d["SBP"] - d["DBP"]
        d["log_ast_alt"] = np.log(d["SGOT_AST"].clip(lower=1) / d["SGOT_ALT"].clip(lower=1))
        d["log_tg_hdl"] = np.log(d["triglyceride"].clip(lower=1) / d["HDL_chole"].clip(lower=1))
        for c in LOG_COLS:
            d[c] = np.log1p(d[c])
        return d.rename(columns={c: f"log_{c}" for c in LOG_COLS})


CATEGORICAL = ["SMK_stat_type_cd"]


def _numeric(X):
    return [c for c in X.columns if c not in CATEGORICAL]


def make_prep():
    """Ortak hazırlık: temizle/türet -> medyan atama + ölçekleme, one-hot."""
    ct = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler())]), _numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
    ], verbose_feature_names_out=False).set_output(transform="pandas")
    return Pipeline([("clean", CleanAndDerive()), ("encode", ct)])


def make_pipe(model, selector="passthrough"):
    return Pipeline([("prep", make_prep()), ("select", selector), ("model", model)])


def evaluate_cv(pipe, X, y, n_jobs=5):
    """5 katlı ÇD: her ölçüt için ortalama, ss ve eğitim skoru."""
    r = cross_validate(pipe, X, y, cv=make_cv(), scoring=SCORING,
                       return_train_score=True, n_jobs=n_jobs)
    out = {}
    for m in SCORING:
        out[f"{m}_mean"] = r[f"test_{m}"].mean()
        out[f"{m}_std"] = r[f"test_{m}"].std(ddof=1)
    out["train_roc_auc"] = r["train_roc_auc"].mean()
    out["fit_time_s"] = r["fit_time"].mean()
    return out


def scores(y_true, proba, threshold=0.5):
    pred = (np.asarray(proba) >= threshold).astype(int)
    return {"roc_auc": roc_auc_score(y_true, proba),
            "pr_auc": average_precision_score(y_true, proba),
            "f1": f1_score(y_true, pred),
            "accuracy": accuracy_score(y_true, pred)}


def fit_and_test(pipe, X_train, y_train, X_test, y_test):
    """Son model: tüm eğitim kümesinde eğit, test kümesinde bir kez puanla."""
    t = time.perf_counter()
    pipe.fit(X_train, y_train)
    fit_s = time.perf_counter() - t
    proba = pipe.predict_proba(X_test)[:, 1]
    return pipe, proba, {**{f"test_{k}": v for k, v in scores(y_test, proba).items()},
                         "full_fit_s": fit_s}


class BinnedMI(TransformerMixin, BaseEstimator):
    """Filtre seçimi: karşılıklı bilgi (MI) en yüksek k öznitelik.

    Boy, kilo ve yaş 5'lik gruplarla kayıtlı olduğundan k-NN tabanlı MI tahmini
    tekrar eden değerlerde yanıltıcıdır; bu yüzden değerler en çok 20 dilime
    ayrılıp kesikli MI hesaplanır. Yalnızca `fit` verisinden öğrenir.
    """

    def __init__(self, k=16, n_bins=20):
        self.k = k
        self.n_bins = n_bins

    def fit(self, X, y):
        y = np.asarray(y)
        self.scores_ = pd.Series(
            {c: mutual_info_score(y, pd.qcut(X[c], self.n_bins, labels=False, duplicates="drop")
                                  if X[c].nunique() > self.n_bins else X[c].factorize()[0])
             for c in X.columns}).sort_values(ascending=False)
        self.selected_ = list(self.scores_.index[:self.k])
        return self

    def transform(self, X):
        return X[self.selected_]


class L1Select(TransformerMixin, BaseEstimator):
    """Gömülü seçim: L1 cezalı lojistik regresyonda katsayısı sıfır olmayanlar."""

    def __init__(self, C=0.002):
        self.C = C

    def fit(self, X, y):
        m = LogisticRegression(l1_ratio=1, alpha=1 / self.C, solver="newton-cd-gram", max_iter=500).fit(X, y)
        self.scores_ = pd.Series(m.coef_[0], index=X.columns)
        self.selected_ = list(self.scores_.index[self.scores_ != 0])
        return self

    def transform(self, X):
        return X[self.selected_]


def one_se_choice(curve):
    """En iyi ortalamadan 1 standart hata içinde kalan en az öznitelikli satır."""
    best = curve.loc[curve["roc_auc"].idxmax()]
    ok = curve[curve["roc_auc"] >= best["roc_auc"] - best["std"] / np.sqrt(N_FOLDS)]
    return ok.sort_values("n_features").iloc[0]


def tune(pipe, grid, X, y, n_iter=None):
    """Izgara (n_iter=None) veya rastgele arama; ölçüt ROC-AUC, ortak katlar."""
    kw = dict(scoring="roc_auc", cv=make_cv(), n_jobs=5, refit=False)
    s = (GridSearchCV(pipe, grid, **kw) if n_iter is None else
         RandomizedSearchCV(pipe, grid, n_iter=n_iter, random_state=SEED, **kw))
    s.fit(X, y)
    r = pd.DataFrame(s.cv_results_).sort_values("rank_test_score")
    tab = pd.DataFrame(list(r["params"])).assign(
        roc_auc=r["mean_test_score"].to_numpy(), std=r["std_test_score"].to_numpy())
    return s.best_params_, tab.round(4)
