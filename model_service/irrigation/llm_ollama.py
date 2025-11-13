# llm_ollama.py
import json, re, requests

OLLAMA_ENDPOINT = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.1:8b"

SYSTEM_PROMPT = """你是專業的作物栽培與灌溉顧問。請依據輸入的作物、生長階段與環境條件，
給出「早/晚各澆多少 cc/m²」、「一天建議次數」與「簡短原因」。
若數值明顯不合理，請做保守調整並明確說明原因。輸出只允許 JSON。"""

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

def suggest_irrigation_with_llm(crop, inputs, model=DEFAULT_MODEL):
    """
    讓 LLM 依照你現有的作物參數 + 當前輸入，產生結構化建議。
    回傳 dict：{
      "times_per_day": int,
      "morning_cc_per_m2": int,
      "evening_cc_per_m2": int,
      "notes": str
    }
    """
    # 只帶必要資訊（避免 prompt 太冗長），但保留關鍵欄位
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
            [{"role": "system", "content": SYSTEM_PROMPT},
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
