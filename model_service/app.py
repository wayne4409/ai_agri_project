# model_service/app.py (已修正 \ua0 錯誤和第 119 行 s 錯誤)

import os
import sys
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS # 確保已 pip install Flask-Cors requests

# --- 設定路徑 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CROP_RECOMMEND_V2_DIR = os.path.join(BASE_DIR, "crop_recommend_v2")
sys.path.append(CROP_RECOMMEND_V2_DIR) # 讓 python 找得到 crop_recommend_v2

# --- 載入 V3 混合推薦 (專家系統 + LLM) ---
try:
    # 1. 載入專家系統
    from recommend import load_profiles, evaluate_crop
    # 註：CROP_V2_WEIGHTS 導入了，但 V3 版的 evaluate_crop() 不再需要它作為參數
    from config import WEIGHTS as CROP_V2_WEIGHTS
    
    profiles_path = os.path.join(CROP_RECOMMEND_V2_DIR, "profiles.json")
    CROP_V2_PROFILES = load_profiles(profiles_path)
    print(f"[INFO] 成功載入 V2 專家推薦系統，共 {len(CROP_V2_PROFILES)} 種作物。")
    EXPERT_SYSTEM_AVAILABLE = True
except Exception as e:
    print(f"[ERROR] 載入 V2 專家推薦模組時發生錯誤: {e}")
    EXPERT_SYSTEM_AVAILABLE = False

try:
    # 2. 載入 Ollama LLM 模組
    from llm_ollama_crop import ai_crop_suggestion
    print("[INFO] 成功載入 V3 Ollama LLM 模組。")
    LLM_AVAILABLE = True
except ImportError as e:
    print(f"[ERROR] 無法載入 V3 Ollama LLM 模組: {e}")
    print("[ERROR] 請確認 llm_ollama_crop.py 存在於 crop_recommend_v2 資料夾中")
    LLM_AVAILABLE = False
except Exception as e:
    print(f"[ERROR] 載入 V3 Ollama LLM 模組時發生未知錯誤: {e}")
    LLM_AVAILABLE = False


# --- Flask App 初始化 ---
app = Flask(__name__)
CORS(app) # 允許跨域請求

# --- API 路由 ---

@app.route("/")
def hello():
    return jsonify({
        "message": "AI Agri Model Service (V3 Hybrid Recommend)",
        "expert_system_status": "Available" if EXPERT_SYSTEM_AVAILABLE else "Failed",
        "llm_system_status": "Available" if LLM_AVAILABLE else "Failed",
    })

# --- V3 混合推薦 API ---
@app.route("/predict/crop", methods=["POST"])
def predict_crop():
    if not EXPERT_SYSTEM_AVAILABLE and not LLM_AVAILABLE:
        return jsonify({"error": "作物推薦系統未啟用"}), 500

    try:
        data = request.get_json(force=True) or {}
        
        # 建立環境輸入字典，允許空值 (None)
        # 我們將 None 轉換為 np.nan，因為 V2 專家系統的 recommend.py 是這樣處理的
        env = {
            "soil_moisture": data.get("soil_moisture"),
            "ec": data.get("ec"),
            "air_humidity": data.get("air_humidity"),
            "rainfall": data.get("rainfall")
        }
        
        # 建立一個傳遞給 V2 專家系統的版本 (None -> np.nan)
        env_v2_expert = {
            k: float(v) if v is not None else np.nan 
            for k, v in env.items()
        }
        
        # 建立一個傳遞給 LLM 的版本 (移除 None 值，使其更簡潔)
        env_v3_llm = {
            k: v for k, v in env.items() if v is not None
        }

        # --- 1. 執行專家系統 ---
        expert_results = []
        if EXPERT_SYSTEM_AVAILABLE:
            try:
                # ✅ [已修正] 移除 CROP_V2_WEIGHTS 參數，V3 的 evaluate_crop 只需要 2 個參數
                results = [evaluate_crop(env_v2_expert, crop) for crop in CROP_V2_PROFILES]
                results.sort(key=lambda x: x["score"], reverse=True)
                expert_results = results[:3] # 取前 3 名
            except Exception as e:
                print(f"[ERROR] V2 專家系統執行失敗: {e}")
                expert_results = [] # 即使失敗也繼續執行 LLM

        # --- 2. 執行 LLM (Ollama) ---
        llm_suggestion = []
        if LLM_AVAILABLE:
            try:
                # 只有在使用者至少提供一個參數時才呼叫 LLM
                if len(env_v3_llm) > 0:
                    llm_suggestion = ai_crop_suggestion(env_v3_llm)
                else:
                    llm_suggestion = [{"name": "AI 助理", "reason": "請至少提供一項環境數據，以便我為您分析。"}]
            except Exception as e:
                print(f"[ERROR] V3 LLM 系統執行失敗: {e}")
                llm_suggestion = [{"name": "AI 助理錯誤", "reason": f"無法連接 Ollama 服務: {e}"}]

        # --- 3. 組合並回傳結果 ---
        return jsonify({
            "expert_system": expert_results,
            "llm_suggestion": llm_suggestion
        }), 200
        
    except Exception as e:
        app.logger.error(f"預測時發生錯誤: {e}")
        # ✅ [已修正] 移除上一版不小心留下的 's'
        return jsonify({"error": f"預測時發生錯誤: {e}"}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)