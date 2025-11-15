# model_service/app.py (V7 - 已整合灌溉系統)

import os
import sys
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib 
import xgboost
from datetime import timedelta, datetime # ✅ [新增] 導入 datetime
from irrigation.llm_ollama import suggest_general_irrigation_with_llm, suggest_irrigation_with_llm

# --- 設定路徑 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CROP_RECOMMEND_V2_DIR = os.path.join(BASE_DIR, "crop_recommend_v2")
sys.path.append(CROP_RECOMMEND_V2_DIR)

# ✅ [新增] 灌溉系統的路徑
IRRIGATION_DIR = os.path.join(BASE_DIR, "irrigation")
sys.path.append(IRRIGATION_DIR)

# --- 模型與資料路徑 ---
XGB_MODEL_DIR = os.path.join(BASE_DIR, "models", "prophet_model") 
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "price_data_raw")


# --- 載入 V3 混合推薦 (專家系統 + LLM) ---
try:
    from recommend import load_profiles, evaluate_crop
    from config import WEIGHTS as CROP_V2_WEIGHTS
    CROP_V2_PROFILES = load_profiles() 
    print(f"[INFO] 成功載入 V2 專家推薦系統，共 {len(CROP_V2_PROFILES)} 種作物。")
    EXPERT_SYSTEM_AVAILABLE = True
except Exception as e:
    print(f"[ERROR] 載入 V2 專家推薦模組時發生錯誤: {e}")
    EXPERT_SYSTEM_AVAILABLE = False

try:
    from llm_ollama_crop import ai_crop_suggestion
    print("[INFO] 成功載入 V3 Ollama LLM 模組。")
    LLM_AVAILABLE = True
except ImportError as e:
    print(f"[ERROR] 無法載入 V3 Ollama LLM 模組: {e}")
    LLM_AVAILABLE = False
except Exception as e:
    print(f"[ERROR] 載入 V3 Ollama LLM 模組時發生未知錯誤: {e}")
    LLM_AVAILABLE = False


# --- 載入價格預測模型 (XGBoost) ---
# (此部分程式碼保持不變)
def get_available_price_models():
    models = {}
    if not os.path.exists(XGB_MODEL_DIR):
        print(f"[WARN] 價格預測模型資料夾不存在: {XGB_MODEL_DIR}")
        return models
    try:
        for f in os.listdir(XGB_MODEL_DIR):
            if f.endswith("_price_model.pkl"):
                crop_name = f.replace("_price_model.pkl", "")
                volume_model_name = f"{crop_name}_volume_model.pkl"
                volume_model_path = os.path.join(XGB_MODEL_DIR, volume_model_name)
                csv_name = f"{crop_name}.data.csv"
                csv_path = os.path.join(DATA_RAW_DIR, csv_name)
                
                if os.path.exists(volume_model_path) and os.path.exists(csv_path):
                    with open(os.path.join(XGB_MODEL_DIR, f), 'rb') as pf:
                        price_model = joblib.load(pf)
                    with open(volume_model_path, 'rb') as vf:
                        volume_model = joblib.load(vf)
                    models[crop_name] = {
                        "price_model": price_model,
                        "volume_model": volume_model,
                        "csv_path": csv_path
                    }
                else:
                     if not os.path.exists(volume_model_path):
                        print(f"[WARN] 找到 {f} 但缺少對應的 {volume_model_name}")
                     if not os.path.exists(csv_path):
                         print(f"[WARN] 找到 {f} 但缺少 {csv_name} 歷史資料 ({csv_path})，無法啟用預測")
    except Exception as e:
        print(f"[ERROR] 載入 XGBoost 模型列表時發生錯誤: {e}")
    return models
AVAILABLE_PRICE_MODELS = get_available_price_models()
if AVAILABLE_PRICE_MODELS:
    print(f"[INFO] 成功載入 {len(AVAILABLE_PRICE_MODELS)} 個 XGBoost 價格預測模型組。")
else:
    print("[WARN] 未載入任何價格預測模型。")


# --- ✅ [新增] 載入灌溉決策系統 ---
try:
    from crops_data import crops as IRRIGATION_CROPS
    from irrigation_logic import recommend_irrigation, get_seasonal_adjustment, predict_irrigation_schedule
    from llm_ollama import suggest_irrigation_with_llm as llm_irrigation_suggestion
    IRRIGATION_SYSTEM_AVAILABLE = True
    print(f"[INFO] 成功載入 V3 灌溉決策系統，共 {len(IRRIGATION_CROPS)} 種作物設定。")
except Exception as e:
    print(f"[ERROR] 載入 V3 灌溉決策系統時發生錯誤: {e}")
    IRRIGATION_SYSTEM_AVAILABLE = False


# --- Flask App 初始化 ---
app = Flask(__name__)
CORS(app) 

# --- ✅ [新增] 從 main.py 移植的融合函式 ---
def _fuse_results(ml_result, llm_result):
    """融合兩個結果：若 LLM 有提供，就取平均或補全文字說明"""
    if not llm_result:
        return ml_result

    fused = ml_result.copy()
    fused["AI補全"] = {
        "times_per_day": llm_result["times_per_day"],
        "morning_cc_per_m2": llm_result["morning_cc_per_m2"],
        "evening_cc_per_m2": llm_result["evening_cc_per_m2"],
        "notes": llm_result["notes"]
    }

    # 融合邏輯：取平均（或依狀況選擇加權）
    fused["最終次數"] = round((ml_result["建議灌溉次數"] + llm_result["times_per_day"]) / 2)
    
    # 計算 LLM 的平均每次水量
    llm_avg_water = (llm_result["morning_cc_per_m2"] + llm_result["evening_cc_per_m2"])
    if llm_result["times_per_day"] > 0:
        llm_avg_water = llm_avg_water / llm_result["times_per_day"]
    else:
        llm_avg_water = 0
        
    fused["最終每次水量(cc)"] = round( (ml_result["每次水量(cc)"] + llm_avg_water) / 2 )
    fused["最終每日總水量(cc)"] = fused["最終每次水量(cc)"] * fused["最終次數"]
    fused["融合說明"] = f"傳統模型 + LLM 平均融合：{llm_result['notes']}"

    return fused
    
# --- 價格預測輔助函式 (保持不變) ---
def convert_date_from_str(x):
    try:
        y, m, d = x.split('/')
        y = int(y) + 1911
        return f"{y}-{m}-{d}"
    except: return None

def create_features(df):
    df_feat = df.copy()
    for k in [1, 7, 14, 28]:
        df_feat[f'price_lag_{k}'] = df_feat['avg_price_kg'].shift(k)
        df_feat[f'volume_lag_{k}'] = df_feat['volume_kg'].shift(k)
    df_feat['price_ma_7'] = df_feat['avg_price_kg'].rolling(7).mean()
    df_feat['volume_ma_7'] = df_feat['volume_kg'].rolling(7).mean()
    df_feat['month'] = df_feat['date'].dt.month
    return df_feat


# --- API 路由 ---

@app.route("/")
def hello():
    return jsonify({
        "message": "AI Agri Model Service (V4 Hybrid Recommend + XGBoost Price)",
        "expert_system_status": "Available" if EXPERT_SYSTEM_AVAILABLE else "Failed",
        "llm_system_status": "Available" if LLM_AVAILABLE else "Failed",
        "price_prediction_status": f"{len(AVAILABLE_PRICE_MODELS)} models loaded",
        "irrigation_system_status": "Available" if IRRIGATION_SYSTEM_AVAILABLE else "Failed"
    })

# --- V3 混合推薦 API (保持不變) ---
@app.route("/predict/crop", methods=["POST"])
def predict_crop():
    if not EXPERT_SYSTEM_AVAILABLE and not LLM_AVAILABLE:
        return jsonify({"error": "作物推薦系統未啟用"}), 500
    try:
        data = request.get_json(force=True) or {}
        env = {
            "soil_moisture": data.get("soil_moisture"),
            "ec": data.get("ec"),
            "air_humidity": data.get("air_humidity"),
            "rainfall": data.get("rainfall")
        }
        env_v2_expert = { k: float(v) if v is not None else np.nan for k, v in env.items() }
        env_v3_llm = { k: v for k, v in env.items() if v is not None }

        expert_results = []
        if EXPERT_SYSTEM_AVAILABLE:
            try:
                results = [evaluate_crop(env_v2_expert, crop) for crop in CROP_V2_PROFILES]
                results.sort(key=lambda x: x["score"], reverse=True)
                expert_results = results[:3]
            except Exception as e:
                print(f"[ERROR] V2 專家系統執行失敗: {e}")
                expert_results = []

        llm_suggestion = []
        if LLM_AVAILABLE:
            try:
                if len(env_v3_llm) > 0:
                    llm_suggestion = ai_crop_suggestion(env_v3_llm)
                else:
                    llm_suggestion = [{"name": "AI 助理", "reason": "請至少提供一項環境數據，以便我為您分析。"}]
            except Exception as e:
                print(f"[ERROR] V3 LLM 系統執行失敗: {e}")
                llm_suggestion = [{"name": "AI 助理錯誤", "reason": f"無法連接 Ollama 服務: {e}"}]

        return jsonify({
            "expert_system": expert_results,
            "llm_suggestion": llm_suggestion
        }), 200
        
    except Exception as e:
        app.logger.error(f"作物推薦預測時發生錯誤: {e}")
        return jsonify({"error": f"預測時發生錯誤: {e}"}), 400


# --- 價格預測 API (保持不變) ---
@app.route("/predict/price", methods=["GET"])
def predict_price():
    crop_name = request.args.get("crop")
    
    if not crop_name:
        return jsonify({
            "available_crops": list(AVAILABLE_PRICE_MODELS.keys())
        }), 200

    if crop_name not in AVAILABLE_PRICE_MODELS:
        return jsonify({"error": f"找不到作物 '{crop_name}' 的預測模型或資料"}), 404
        
    try:
        model_data = AVAILABLE_PRICE_MODELS[crop_name]
        price_model = model_data["price_model"]
        volume_model = model_data["volume_model"]
        csv_path = model_data["csv_path"]

        df_hist = pd.read_csv(csv_path, encoding='big5')
        df_hist['date'] = df_hist['date'].astype(str).apply(convert_date_from_str)
        df_hist['date'] = pd.to_datetime(df_hist['date'], errors='coerce')
        df_hist['volume_kg'] = df_hist['volume_kg'].astype(str).str.replace(',', '').astype(float)
        df_hist = df_hist.dropna(subset=['date', 'avg_price_kg', 'volume_kg'])
        df_hist = df_hist.sort_values('date').reset_index(drop=True)

        predictions = []
        df_context = df_hist.tail(60).copy() 
        last_date = df_context['date'].max()

        for i in range(1, 8):
            future_date = last_date + timedelta(days=i)
            future_row = pd.DataFrame([{'date': future_date}])
            
            df_temp = pd.concat([df_context, future_row], ignore_index=True)
            df_features = create_features(df_temp)
            features_to_predict = df_features.iloc[-1:]

            X_price_feat = features_to_predict[['price_lag_1','price_lag_7','price_lag_14','price_lag_28',
                                                'price_ma_7','volume_lag_1','volume_ma_7','month']]
            X_vol_feat = features_to_predict[['volume_lag_1','volume_lag_7','volume_lag_14','volume_lag_28',
                                              'volume_ma_7','price_lag_1','price_ma_7','month']]

            pred_price = price_model.predict(X_price_feat)[0]
            pred_volume = volume_model.predict(X_vol_feat)[0]
            
            df_context.loc[df_context.index[-1], 'avg_price_kg'] = pred_price
            df_context.loc[df_context.index[-1], 'volume_kg'] = pred_volume
            
            predictions.append({
                "date": future_date.strftime('%Y-%m-%d'),
                "predicted_price": round(float(pred_price), 2),
                "price_upper": 0, "price_lower": 0,
                "predicted_volume": round(float(pred_volume), 0),
                "volume_upper": 0, "volume_lower": 0,
            })
            
        return jsonify({
            "crop_name": crop_name,
            "forecast": predictions
        }), 200

    except Exception as e:
        app.logger.error(f"價格預測時發生錯誤 ({crop_name}): {e}", exc_info=True)
        return jsonify({"error": f"預測時發生錯誤: {e}"}), 500


# --- ✅ [新增] V3 灌溉決策 API ---
@app.route("/predict/irrigation", methods=["POST"])
def predict_irrigation():
    if not IRRIGATION_SYSTEM_AVAILABLE:
        return jsonify({"error": "灌溉決策系統未啟用"}), 500

    try:
        inputs = request.get_json(force=True)
        if not inputs:
            return jsonify({"error": "未收到輸入資料"}), 400

        # 1. 驗證核心欄位 (根據 main.py 的邏輯)
        core_fields = ["crop_id", "soil_moisture", "ec", "soil_type"]
        missing_core = [f for f in core_fields if f not in inputs or inputs[f] is None]
        if missing_core:
            return jsonify({"error": f"資料不足，缺少必要欄位：{', '.join(missing_core)}"}), 400
        
        # 2. 獲取作物資料
        crop_id = inputs['crop_id']
        crop = next((c for c in IRRIGATION_CROPS if c["id"] == crop_id), None)
        if not crop:
            return jsonify({"error": f"找不到作物 ID: {crop_id}"}), 404
        
        # 3. 檢查其他欄位是否有缺漏
        # (我們需要所有欄位來執行 ML/LLM 融合)
        all_fields = core_fields + ["air_humidity", "rainfall", "area", "temperature", "growth_stage"]
        
        # 檢查是否有任何欄位是 None (但 'area' 可以是 None)
        # 為了簡化 API，我們要求所有欄位都必須提供
        missing_fields = [f for f in all_fields if f not in inputs or inputs[f] is None]
        if missing_fields:
             return jsonify({"error": f"資料不足，請提供完整欄位：{', '.join(missing_fields)}"}), 400

        # 4. 補充季節資料
        current_month = datetime.now().month
        season_data = get_seasonal_adjustment(current_month)
        inputs["season"] = season_data["season"]

        # 5. 執行完整推薦 (專家 + LLM + 融合 + 預測)
        # (因為 API 應始終回傳完整資料，我們不採用 main.py 的 "僅 LLM" 模式)
        
        result_ml = recommend_irrigation(IRRIGATION_CROPS, crop_id, inputs)
        llm_suggestion = llm_irrigation_suggestion(crop, inputs)
        fused_result = _fuse_results(result_ml, llm_suggestion)
        
        # 預測未來 7 天排程
        schedule = predict_irrigation_schedule(crop_id, inputs, days=7)
        
        # 6. 回傳完整結果
        return jsonify({
            "expert_system": result_ml,
            "llm_system": llm_suggestion,
            "fused_recommendation": fused_result,
            "schedule": schedule
        }), 200

    except Exception as e:
        app.logger.error(f"灌溉決策時發生錯誤: {e}", exc_info=True)
        return jsonify({"error": f"預測時發生錯誤: {e}"}), 500
    
    
@app.route('/llm-only-advice', methods=['POST'])
def llm_only_advice():
    try:
        # 獲取與 /irrigation 相同的 DTO
        inputs = request.json
        
        # 檢查必要欄位 (可選，但推薦)
        required_keys = ['crop_id', 'soil_moisture', 'ec', 'soil_type', 'air_humidity', 
                         'rainfall', 'area', 'temperature', 'growth_stage']
        if not all(key in inputs for key in required_keys):
            return jsonify({"message": "缺少必要欄位"}), 400

        # 直接呼叫新的 LLM 通用函數
        # 注意：inputs['crop_id'] 此時是 "超級茄子" 之類的名稱
        llm_result = suggest_general_irrigation_with_llm(inputs)
        
        if llm_result.get("times_per_day", 0) == 0:
             # 如果 LLM 失敗了
             return jsonify({"message": llm_result["notes"]}), 500

        # 成功，直接回傳 LLM 的 JSON 結果
        return jsonify(llm_result), 200

    except Exception as e:
        return jsonify({"message": f"LLM-Only 服務錯誤: {e}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)