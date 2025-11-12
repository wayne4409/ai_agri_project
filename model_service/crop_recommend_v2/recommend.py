# recommend.py (完整修正版 V3)
import json
import numpy as np
import os
import sys
from config import WEIGHTS, SHOW_DETAIL

# 導入 LLM 模組，但增加 try...except 以防 app.py 以外的程式執行
try:
    from llm_ollama_crop import ai_crop_suggestion
except ImportError:
    # 允許在沒有 llm_ollama_crop.py 的情況下單獨執行此文件
    def ai_crop_suggestion(env):
        print("警告：LLM 模組未找到。")
        return None

def load_profiles(file_path="profiles.json"):
    # 確保路徑是相對於此檔案
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, file_path)
    
    with open(full_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["crops"]

# === 原梯形隸屬函數不變 ===
def membership_score(x, a, b, c, d, cap=0.95):
    # V3 允許 None 和 np.nan
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
        
    if b == c:  # 三角形
        if x <= a or x >= d:
            return 0.0
        m = b
        score = (x - a) / (m - a) if x < m else (d - x) / (d - m)
        return max(0.0, min(cap, score))
    else:  # 梯形
        if x <= a or x >= d:
            return 0.0
        if b <= x <= c:
            return cap
        score = (x - a) / (b - a) if x < b else (d - x) / (d - c)
        return max(0.0, min(cap, score))

# === 完整的 V3 專家系統邏輯 ===
def evaluate_crop(env, crop):
    scores = {}
    valid_factors = 0
    total_weight = 0.0
    
    # 獲取總權重，用於計算信心度
    total_available_weight = sum(WEIGHTS.values())
    if total_available_weight == 0:
         total_available_weight = 1.0 # 避免除以零

    for factor, weight in WEIGHTS.items():
        user_value = env.get(factor) # 可能是 float, None, 或 np.nan
        
        # 檢查使用者是否有輸入此項數據
        if user_value is not None and not (isinstance(user_value, float) and np.isnan(user_value)):
            
            # ✅ [已修正]：從 "profile" 改為 "factors"
            profile = crop["factors"].get(factor)
            
            if profile:
                # 'a', 'b', 'c', 'd' 是梯形函數的四個點
                a, b, c, d = profile
                score = membership_score(user_value, a, b, c, d)
                
                if score is not None:
                    scores[factor] = score
                    valid_factors += 1
                    total_weight += weight
                else:
                    scores[factor] = None # 雖然有值，但可能超出範圍 (e.g., score=0)
            else:
                scores[factor] = None # 作物 profile 中沒有此因子
        else:
            scores[factor] = None # 使用者未輸入此因子

    # --- 計算總分 ---
    if total_weight == 0:
        # 使用者沒有輸入任何與此作物相關的數據
        total_score = 0.0
        confidence = 0.0
        explanation = "環境資料不足，無法評估"
    else:
        # 正規化權重並計算總分
        normalized_score = 0.0
        for factor, score in scores.items():
            if score is not None:
                # 正規化權重 (weight / total_weight)
                normalized_score += score * (WEIGHTS[factor] / total_weight)
        
        total_score = round(normalized_score, 3)
        
        # --- 計算信心度 (V3 邏輯) ---
        # 信心度 = (有評分到的權重總和) / (所有因子的權重總和)
        confidence = round(total_weight / total_available_weight, 2)

        # --- 產生簡評 (V3 邏輯) ---
        if confidence < 0.5:
            explanation = f"資料不全 ({valid_factors}/{len(WEIGHTS)})，評估僅供參考。"
        else:
            # 找出分數 * 權重 最高的因子
            top_factor = max(
                (f for f in scores if scores[f] is not None), 
                key=lambda f: scores[f] * WEIGHTS[f],
                default=None
            )
            if top_factor and scores[top_factor] > 0.7:
                explanation = f"與 '{crop['name']}' 的 '{top_factor}' 條件最匹配。"
            elif total_score > 0.6:
                explanation = "整體環境條件適合。"
            elif total_score > 0.3:
                explanation = "環境條件尚可。"
            else:
                explanation = "環境條件匹配度低。"

    # [關鍵]：回傳一個 DICT (字典)
    return {
        "name": crop["name"],
        "score": total_score,
        "confidence": confidence,
        "explanation": explanation,
        "details": {k: (round(v, 2) if v is not None else None) for k, v in scores.items()} if SHOW_DETAIL else "Disabled"
    }
# === 修正結束 ===


# V3 版本中，這個 run_recommend() 僅用於獨立測試 recommend.py
def run_recommend():
    try:
        profiles_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profiles.json")
        crops = load_profiles(profiles_path)
    except FileNotFoundError:
        print(f"錯誤：找不到 {profiles_path}")
        print("請確保 profiles.json 檔案與 recommend.py 在同一個資料夾中")
        return
        
    print("=== 智慧作物推薦系統 (演算法優先 + Ollama 補全) ===")
    print("請輸入目前環境數值（可留空）")
    env = {}
    env_llm = {}
    try:
        val = input("土壤濕度(%)：")
        if val: env["soil_moisture"] = float(val); env_llm["soil_moisture"] = env["soil_moisture"]
        
        val = input("電導度 EC (mS/cm)：")
        if val: env["ec"] = float(val); env_llm["ec"] = env["ec"]
        
        val = input("空氣濕度(%)：")
        if val: env["air_humidity"] = float(val); env_llm["air_humidity"] = env["air_humidity"]

        val = input("降雨量 (mm/週)：")
        if val: env["rainfall"] = float(val); env_llm["rainfall"] = env["rainfall"]

    except ValueError:
        print("⚠ 錯誤：請輸入數字或留空。")
        return

    # ===== 檢查是否有缺值 =====
    has_missing = len(env_llm) < len(WEIGHTS)

    # ===== 先跑你的梯形演算法 =====
    # 補全 env，將缺失值設為 None (或 np.nan，但 V3 函式已可處理 None)
    env_full = {
        "soil_moisture": env.get("soil_moisture"),
        "ec": env.get("ec"),
        "air_humidity": env.get("air_humidity"),
        "rainfall": env.get("rainfall")
    }
    
    results = [evaluate_crop(env_full, crop) for crop in crops]
    results.sort(key=lambda x: x["score"], reverse=True)
    
    if not results:
        print("錯誤：沒有作物可評估。")
        return
        
    top_conf = results[0]["confidence"]

    # ===== 梯形演算法優先顯示 =====
    print("\n--- 演算法推薦 (Top 3) ---")
    for i, r in enumerate(results[:3], 1):
        print(f"{i}. {r['name']} │ 總分:{r['score']} │ 信心:{r['confidence']} │ {r['explanation']}")

    # ===== 檢查是否需呼叫 AI =====
    if has_missing or top_conf < 0.4:
        print("\n⚙️ 環境資料不足或信心偏低，啟用 Ollama AI 補全建議中...")
        try:
            ai_result = ai_crop_suggestion(env_llm) # 傳遞只有數值的 dict
            if ai_result:
                print("\n🤖 AI 建議作物：")
                for r in ai_result:
                    print(f" - {r['name']}：{r['reason']}")
            else:
                print("⚠️ Ollama 未回應或模型未啟動，僅顯示演算法結果。")
        except Exception as e:
            print(f"⚠️ Ollama 呼叫失敗: {e}")

    print("\n✅ 最終建議：演算法結果優先，AI 作為參考。")

if __name__ == "__main__":
    # 需要將父目錄加入 sys.path 才能找到 llm_ollama_crop
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(BASE_DIR)
    
    run_recommend()