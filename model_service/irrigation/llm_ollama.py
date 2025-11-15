# llm_ollama.py
import json, re, requests

OLLAMA_ENDPOINT = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.1:8b"

# --- 這是「原始」函數 (軌道1) 需要的 Prompt ---
SYSTEM_PROMPT = """你是專業的作物栽培與灌溉顧問。請依據輸入的作物、生長階段與環境條件，
給出「早/晚各澆多少 cc/m²」、「一天建議次數」與「簡短原因」。
若數值明顯不合理，請做保守調整並明確說明原因。輸出只允許 JSON。"""

# --- 這是「新」函數 (軌道2) 需要的 Prompt ---
GENERAL_SYSTEM_PROMPT = """你是專業的作物栽培與灌溉顧問。
請依據使用者輸入的作物名稱與環境條件，**僅使用你的通用知識**來提供建議。
給出「早/晚各澆多少 cc/m²」、「一天建議次數」與「簡短原因」。
輸出只允許 JSON。"""

# --- 這是共用的輔助函數 ---
def _chat_ollama(messages, model=DEFAULT_MODEL, temperature=0.2, timeout=60):
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature}
    }
    r = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    return data["message"]["content"]


# ✅ [函數 1 - 原始函數]
# ----------------------------------------------------
def suggest_irrigation_with_llm(crop, inputs, model=DEFAULT_MODEL):
    """
    讓 LLM 依照你現有的作物參數 + 當前輸入，產生結構化建議。
    (這是給在資料庫中的作物使用的 - 軌道 1)
    """
    compact = {
        "crop": {"id": crop["id"], "name": crop["name"]},
        "inputs": {
            "soil_moisture": inputs.get("soil_moisture"),
            "ec": inputs.get("ec"),
            "air_humidity": inputs.get("air_humidity"),
            "rainfall": inputs.get("rainfall"),
            "area": inputs.get("area"),
            "temperature": inputs.get("temperature"),
            "soil_type": inputs.get("soil_type", "loamy"),
            "growth_stage": inputs.get("growth_stage", "vegetative"),
            "season": inputs.get("season")
        },
        "crop_windows": crop.get("factors", {}),
        "stage_multipliers": crop.get("growth_stages", {}),
        "kc_values": crop.get("kc_values", {}),
        "max_water_capacity": crop.get("max_water_capacity", 1000)
    }

    schema = {
        "type": "object",
        "properties": {
            "times_per_day": {"type": "integer", "minimum": 1},
            "morning_cc_per_m2": {"type": "integer", "minimum": 0},
            "evening_cc_per_m2": {"type": "integer", "minimum": 0},
            "notes": {"type": "string"}
        },
        "required": ["times_per_day", "morning_cc_per_m2", "evening_cc_per_m2", "notes"]
    }

    user_prompt = f"""
請根據下列 JSON 給出番茄/各作物的灌溉建議（*僅回傳 JSON，符合此 schema*）。
資料：
{json.dumps(compact, ensure_ascii=False, indent=2)}

JSON Schema：
{json.dumps(schema, ensure_ascii=False, indent=2)}

輸出格式（僅 JSON，無其他文字）：
{{
  "times_per_day": 2,
  "morning_cc_per_m2": 250,
  "evening_cc_per_m2": 250,
  "notes": "簡要原因，若與一般規範不同，請說明。"
}}
""".strip()

    try:
        text = _chat_ollama(
            [{"role": "system", "content": SYSTEM_PROMPT}, # ⬅️ 使用原始 Prompt
             {"role": "user", "content": user_prompt}],
            model=model
        )
        # 嘗試抓出純 JSON
        m = re.search(r"\{.*\}", text, flags=re.S)
        data = json.loads(m.group(0)) if m else {}
        # 容錯：確保必要欄位存在
        return {
            "times_per_day": int(data.get("times_per_day", 2)),
            "morning_cc_per_m2": int(data.get("morning_cc_per_m2", 200)),
            "evening_cc_per_m2": int(data.get("evening_cc_per_m2", 200)),
            "notes": str(data.get("notes", "（LLM 無補充說明）"))
        }
    except Exception as e:
        # Ollama 沒開 / 網路 / 解析錯誤 → 回傳 None 讓上層決策
        return None


# ✅ [函數 2 - 新增函數]
# ----------------------------------------------------
def suggest_general_irrigation_with_llm(inputs, model=DEFAULT_MODEL):
    """
    讓 LLM 依照"通用知識"產生建議 (當作物不在資料庫時使用)。
    (這是給未在資料庫中的作物使用的 - 軌道 2)
    """
    
    compact = {
        "crop_name": inputs.get("crop_id"), # 傳入的是 "超級茄子"
        "inputs": {
            "soil_moisture": inputs.get("soil_moisture"),
            "ec": inputs.get("ec"),
            "air_humidity": inputs.get("air_humidity"),
            "rainfall": inputs.get("rainfall"),
            "temperature": inputs.get("temperature"),
            "soil_type": inputs.get("soil_type", "loamy"),
            "growth_stage": inputs.get("growth_stage", "vegetative"),
        }
    }

    schema = {
        "type": "object",
        "properties": {
            "times_per_day": {"type": "integer", "minimum": 1},
            "morning_cc_per_m2": {"type": "integer", "minimum": 0},
            "evening_cc_per_m2": {"type": "integer", "minimum": 0},
            "notes": {"type": "string"}
        },
        "required": ["times_per_day", "morning_cc_per_m2", "evening_cc_per_m2", "notes"]
    }

    user_prompt = f"""
請根據下列資料，為作物「{compact['crop_name']}」提供灌溉建議 (*僅回傳 JSON，符合此 schema*)。
這是一個不在標準資料庫中的作物，請依賴你的通用知識庫。

資料：
{json.dumps(compact['inputs'], ensure_ascii=False, indent=2)}

JSON Schema：
{json.dumps(schema, ensure_ascii=False, indent=2)}

輸出格式（僅 JSON，無其他文字）：
{{
  "times_per_day": 2,
  "morning_cc_per_m2": 250,
  "evening_cc_per_m2": 250,
  "notes": "簡要原因，這是一個基於通用知識的猜測。"
}}
""".strip()

    try:
        text = _chat_ollama(
            [{"role": "system", "content": GENERAL_SYSTEM_PROMPT}, # ⬅️ 使用新的 Prompt
             {"role": "user", "content": user_prompt}],
            model=model
        )
        m = re.search(r"\{.*\}", text, flags=re.S)
        data = json.loads(m.group(0)) if m else {}
        return {
            "times_per_day": int(data.get("times_per_day", 1)),
            "morning_cc_per_m2": int(data.get("morning_cc_per_m2", 150)),
            "evening_cc_per_m2": int(data.get("evening_cc_per_m2", 150)),
            "notes": str(data.get("notes", "（LLM 通用建議）"))
        }
    except Exception as e:
        print(f"Error in suggest_general_irrigation_with_llm: {e}")
        # 回傳一個固定的錯誤結構
        return {
            "times_per_day": 0,
            "morning_cc_per_m2": 0,
            "evening_cc_per_m2": 0,
            "notes": f"LLM 通用建議失敗: {e}"
        }