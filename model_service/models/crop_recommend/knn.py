import joblib
import numpy as np
import os

# === 模型與編碼器位置 ===
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MODEL_PATH = os.path.join(BASE, "models", "crop_recommend", "knn_model.pkl")
ENCODER_PATH = os.path.join(BASE, "models", "crop_recommend", "label_encoder.pkl")

# === 載入模型與編碼器 ===
model = joblib.load(MODEL_PATH)
le = joblib.load(ENCODER_PATH)

# === 把五組(min, max) 轉成10維特徵 ===
def _ranges_to_10_features(temp, hum, rain, ph, sun):
    t_c = (temp[0]+temp[1])/2; t_w = (temp[1]-temp[0])/2
    h_c = (hum[0]+hum[1])/2;   h_w = (hum[1]-hum[0])/2
    r_c = (rain[0]+rain[1])/2; r_w = (rain[1]-rain[0])/2
    p_c = (ph[0]+ph[1])/2;     p_w = (ph[1]-ph[0])/2
    s_c = (sun[0]+sun[1])/2;   s_w = (sun[1]-sun[0])/2
    return np.array([[t_c, h_c, r_c, p_c, s_c, t_w, h_w, r_w, p_w, s_w]])

# === 預測推薦作物 ===
def knn_recommend(temp, hum, rain, ph, sun):
    X = _ranges_to_10_features(temp, hum, rain, ph, sun)
    pred_idx = model.predict(X)
    crops = le.inverse_transform(pred_idx)  # ← 關鍵：轉回 crop 名稱
    return crops.tolist()
