# llm_ollama_crop.py
import requests, json, re

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "llama3.1:8b"

def _ask_ollama(messages):
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": MODEL,
            "messages": messages,
            "stream": False
        })
        r.raise_for_status()
        return r.json()["message"]["content"]
    except Exception as e:
        print("⚠️ Ollama 連線失敗：", e)
        return None

def ai_crop_suggestion(env):
    """使用 LLM 給出作物建議"""
    prompt = f"""
你是一位農業顧問，請根據以下環境資料給出3個最適合種植的作物名稱，並說明原因。
環境資料：
{json.dumps(env, ensure_ascii=False, indent=2)}

輸出格式為 JSON，例如：
[
  {{"name": "番茄", "reason": "對中等濕度與高EC適應良好"}},
  {{"name": "青江菜", "reason": "耐濕性強，生長快速"}},
  {{"name": "茄子", "reason": "耐熱，對水分需求穩定"}}
]
"""
    resp = _ask_ollama([{"role": "user", "content": prompt}])
    if not resp:
        return None
    m = re.search(r"\[.*\]", resp, re.S)
    try:
        return json.loads(m.group(0))
    except Exception:
        return [{"name": "（AI 無法解析輸出）", "reason": resp.strip()}]
