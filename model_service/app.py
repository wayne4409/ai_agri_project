from flask import Flask, request, jsonify
import sys, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
sys.path.append(MODELS_DIR)

app = Flask(__name__)

# ====== 作物推薦：KNN / 決策樹 ======
# 依你的檔案命名調整 import；若是 knn_predict.py 就改那個檔名
try:
    from crop_recommend.knn import knn_recommend
except Exception as e:
    knn_recommend = None
    print("[WARN] knn_recommend not available:", e)

# 我們會新增這支 decision_tree_predict.py（見下一步）
try:
    from crop_recommend.decision_tree_predict import decision_tree_recommend
except Exception as e:
    decision_tree_recommend = None
    print("[WARN] decision_tree_recommend not available:", e)

def _ranges_to_10_features(temp, hum, rain, ph, sun):
    """把五組(min,max) 轉成 10 維（中心＋半寬），與你的訓練特徵對齊"""
    t_c = (temp[0]+temp[1])/2; t_w = (temp[1]-temp[0])/2
    h_c = (hum[0]+hum[1])/2;   h_w = (hum[1]-hum[0])/2
    r_c = (rain[0]+rain[1])/2; r_w = (rain[1]-rain[0])/2
    p_c = (ph[0]+ph[1])/2;     p_w = (ph[1]-ph[0])/2
    s_c = (sun[0]+sun[1])/2;   s_w = (sun[1]-sun[0])/2
    return [t_c, h_c, r_c, p_c, s_c, t_w, h_w, r_w, p_w, s_w]

@app.route("/predict/crop", methods=["POST"])
def predict_crop():
    """
    body 範例：
    {
      "temperature_range":[20,28],
      "humidity_range":[60,80],
      "rainfall_range":[80,160],
      "ph_range":[6.0,7.0],
      "sunlight_range":[6,9]
    }
    """
    try:
        data = request.get_json(force=True) or {}
        temp = tuple(data.get("temperature_range", [20, 28]))
        hum  = tuple(data.get("humidity_range",    [60, 80]))
        rain = tuple(data.get("rainfall_range",    [80, 160]))
        ph   = tuple(data.get("ph_range",          [6.0, 7.0]))
        sun  = tuple(data.get("sunlight_range",    [6, 9]))

        # 傳遞五組範圍給各模型（建議模型內部再轉 10 維）
        out = {}
        if knn_recommend:
            out["knn_recommend"] = knn_recommend(temp, hum, rain, ph, sun)
        if decision_tree_recommend:
            out["decision_tree_recommend"] = decision_tree_recommend(temp, hum, rain, ph, sun)

        if not out:
            return jsonify({"error": "No crop recommenders available"}), 500

        return jsonify(out), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# （可選）其他模型，例如 Prophet / RL，可用同樣方式擴增：
# /predict/price, /predict/irrigation ...


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
