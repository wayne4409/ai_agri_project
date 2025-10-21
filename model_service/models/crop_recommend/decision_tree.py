# -*- coding: utf-8 -*-
"""
用途：用決策樹做作物推薦（與 knn 相同特徵工程）
"""
import os, joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
RAW  = os.path.join(BASE, "data", "raw", "crop_profiles.csv")
OUT_DIR = os.path.join(BASE, "models", "crop_recommend")
os.makedirs(OUT_DIR, exist_ok=True)

FEATURES = [
    ("temperature_min","temperature_max"),
    ("humidity_min","humidity_max"),
    ("rainfall_min","rainfall_max"),
    ("ph_min","ph_max"),
    ("sunlight_min","sunlight_max"),
]

def build_features(df):
    Xc, Xw = [], []
    for lo, hi in FEATURES:
        c = (df[lo].values + df[hi].values) / 2.0
        w = (df[hi].values - df[lo].values) / 2.0
        Xc.append(c); Xw.append(w)
    return np.vstack(Xc + Xw).T

def main():
    df = pd.read_csv(RAW)
    X = build_features(df)
    le = LabelEncoder()
    y = le.fit_transform(df["crop"].values)

    clf = DecisionTreeClassifier(max_depth=5, random_state=42)
    clf.fit(X, y)

    joblib.dump(clf, os.path.join(OUT_DIR, "dt_model.pkl"))
    joblib.dump(le,  os.path.join(OUT_DIR, "label_encoder.pkl"))
    print("[OK]")
