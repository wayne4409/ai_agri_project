# irrigation_logic.py
import math
from datetime import datetime, timedelta

def trapezoidal_membership(x, a, b, c, d):
    """梯形隸屬函數"""
    if x <= a or x >= d:
        return 0
    elif a < x < b:
        return (x - a) / (b - a)
    elif b <= x <= c:
        return 1
    elif c < x < d:
        return (d - x) / (d - c)

def gaussian_membership(x, mean, std):
    """高斯隸屬函數"""
    return math.exp(-((x - mean) ** 2) / (2 * std ** 2))

def improved_membership(x, params):
    """改進的隸屬函數，支援多種類型"""
    if params['type'] == 'trapezoidal':
        return trapezoidal_membership(x, *params['points'])
    elif params['type'] == 'gaussian':
        return gaussian_membership(x, params['mean'], params['std'])
    elif params['type'] == 'triangular':
        a, b, c = params['points']
        if x <= a or x >= c:
            return 0
        elif a < x <= b:
            return (x - a) / (b - a)
        else:
            return (c - x) / (c - b)
    return 0

def get_seasonal_adjustment(month):
    """根據月份獲取季節調整係數"""
    if month in [12, 1, 2]:
        return {"season": "winter", "water_multiplier": 0.7, "ec_adjust": 1.1, "temp_adjust": -5}
    elif month in [3, 4, 5]:
        return {"season": "spring", "water_multiplier": 0.9, "ec_adjust": 1.0, "temp_adjust": 0}
    elif month in [6, 7, 8]:
        return {"season": "summer", "water_multiplier": 1.3, "ec_adjust": 0.9, "temp_adjust": 5}
    else:  # 9, 10, 11
        return {"season": "autumn", "water_multiplier": 1.0, "ec_adjust": 1.0, "temp_adjust": 0}

def soil_type_correction(soil_type):
    """根據土壤類型調整係數"""
    soil_properties = {
        "sandy": {"water_multiplier": 1.3, "frequency_multiplier": 1.2, "fertility": 0.8},
        "clay": {"water_multiplier": 0.7, "frequency_multiplier": 0.8, "fertility": 1.2},
        "loamy": {"water_multiplier": 1.0, "frequency_multiplier": 1.0, "fertility": 1.0},
        "silty": {"water_multiplier": 0.9, "frequency_multiplier": 0.9, "fertility": 1.1}
    }
    return soil_properties.get(soil_type, soil_properties["loamy"])

def growth_stage_adjustment(crop, growth_stage):
    """根據生長階段調整"""
    stages = crop.get('growth_stages', {})
    return stages.get(growth_stage, {"water_multiplier": 1.0, "ec_multiplier": 1.0})

def calculate_evapotranspiration(temperature, humidity, season_data, crop_kc):
    """計算參考蒸散量 (簡化版)"""
    # 修正的ET0計算 - 使用更合理的公式
    # 基礎溫度影響
    base_et0 = 0.5 + (temperature + season_data['temp_adjust'] - 15) * 0.05
    
    # 濕度修正 (濕度越低，蒸散越高)
    humidity_factor = 1.0 + (50 - min(humidity, 80)) * 0.01
    
    # 季節修正
    season_factor = season_data['water_multiplier']
    
    # 作物係數調整
    crop_et = base_et0 * crop_kc * humidity_factor * season_factor
    
    return max(1.0, min(8.0, crop_et))  # 限制在合理範圍 1-8 mm/day

def water_balance_model(crop, inputs, season_data):
    """修正的水分平衡模型"""
    # 獲取作物係數 (根據生長階段)
    growth_stage = inputs.get('growth_stage', 'vegetative')
    stage_mapping = {
        'seedling': 'initial',
        'vegetative': 'mid', 
        'flowering': 'mid',
        'fruiting': 'late'
    }
    kc = crop['kc_values'][stage_mapping.get(growth_stage, 'mid')]
    
    # 計算蒸散量
    et = calculate_evapotranspiration(
        inputs['temperature'], 
        inputs['air_humidity'], 
        season_data, 
        kc
    )
    
    # 有效降雨量 (假設70%有效，但根據土壤類型調整)
    soil_correction = soil_type_correction(inputs.get('soil_type', 'loamy'))
    effective_rainfall = inputs['rainfall'] * 0.7 * soil_correction['water_multiplier']
    
    # 土壤水分狀況評估
    current_moisture = inputs['soil_moisture']
    optimal_range = crop['factors']['soil_moisture']
    moisture_deficit = 0
    
    # 如果當前濕度低於最適範圍，計算水分缺口
    if current_moisture < optimal_range[1]:  # 低於最適下限
        moisture_deficit = (optimal_range[1] - current_moisture) * 2  # 轉換為mm
    
    # 淨灌溉需求 = 蒸散量 - 有效降雨 + 水分缺口
    net_irrigation = max(0, et - effective_rainfall + moisture_deficit)
    
    return net_irrigation, et, effective_rainfall

def irrigation_index(crop, inputs):
    """改進的環境適宜度計算"""
    total = 0
    weights_total = sum(crop['weights'])
    
    # 定義隸屬函數參數
    membership_params = {
        'soil_moisture': {'type': 'trapezoidal', 'points': crop['factors']['soil_moisture']},
        'ec': {'type': 'trapezoidal', 'points': crop['factors']['ec']},
        'air_humidity': {'type': 'trapezoidal', 'points': crop['factors']['air_humidity']},
        'rainfall': {'type': 'trapezoidal', 'points': crop['factors']['rainfall']},
        'temperature': {'type': 'gaussian', 'mean': sum(crop['factors']['temperature'][1:3])/2, 'std': 3}
    }
    
    for i, (factor_name, weight) in enumerate(zip(crop['factors'].keys(), crop['weights'])):
        x = inputs[factor_name]
        params = membership_params[factor_name]
        μ = improved_membership(x, params)
        total += μ * weight
    
    return total / weights_total

def irrigation_level(index):
    """改進的灌溉等級判斷"""
    if index < 0.3:
        return "HIGH", "環境條件較差，急需灌溉"
    elif index < 0.5:
        return "MEDIUM_HIGH", "環境條件稍差，建議灌溉"
    elif index < 0.7:
        return "MEDIUM", "環境條件一般，正常灌溉"
    elif index < 0.85:
        return "LOW", "環境條件良好，減少灌溉"
    else:
        return "VERY_LOW", "環境條件優秀，無需灌溉"

def advanced_irrigation_recommendation(crop, area, ec, level, net_irrigation, soil_correction, season_correction, growth_correction):
    """修正的灌溉推薦演算法"""
    # 基礎灌溉量 (mm → cc/m²)
    # 1mm 降雨量 = 1升/平方米 = 1000 cc/m²
    base_water = net_irrigation * 1000  # 轉換為 cc/m²
    
    # 應用所有校正
    corrected_water = base_water * soil_correction['water_multiplier'] * \
                     season_correction['water_multiplier'] * \
                     growth_correction['water_multiplier']
    
    # 確保不超過最大容量且不低於最小值
    max_water = crop.get('max_water_capacity', 1000)
    min_water = 50  # 最小灌溉量 cc/m²
    
    corrected_water = max(min_water, min(corrected_water, max_water))
    
    # 根據等級調整
    level_multipliers = {
        "HIGH": 1.4, "MEDIUM_HIGH": 1.2, "MEDIUM": 1.0, 
        "LOW": 0.6, "VERY_LOW": 0.3
    }
    
    final_water = corrected_water * level_multipliers.get(level, 1.0)
    total_water = final_water * area
    
    # 灌溉次數決定
    if level in ["HIGH", "MEDIUM_HIGH"]:
        times = 2
    elif level == "MEDIUM":
        times = 2
    else:
        times = 1
    
    # 如果水量很少但需要灌溉，至少保證最小量
    if times > 0 and final_water < 100:
        final_water = 100  # 最小單次灌溉量
        total_water = final_water * area
    
    # 肥料計算
    ec_multipliers = {
        "HIGH": 1.2, "MEDIUM_HIGH": 1.1, "MEDIUM": 1.0, 
        "LOW": 0.9, "VERY_LOW": 0.8
    }
    
    fertilizer_ec = ec * ec_multipliers.get(level, 1.0) * \
                   soil_correction['fertility'] * \
                   growth_correction['ec_multiplier']
    
    return times, final_water, total_water, fertilizer_ec

def get_detailed_advice(crop, index, level, soil_type, season, net_irrigation):
    """生成詳細建議"""
    advice = ""
    
    if index < 0.4:
        advice = "⚠️ 警告：環境條件不佳，請立即檢查灌溉系統並考慮增加灌溉頻率。"
    elif index < 0.6:
        advice = "📋 建議：環境條件需要改善，請按建議進行灌溉。"
    else:
        advice = "✅ 良好：環境條件適合作物生長，保持當前管理。"
    
    # 根據淨灌溉需求給出具體建議
    if net_irrigation > 5:
        advice += f" 💧高水分需求：建議加強灌溉管理。"
    elif net_irrigation > 2:
        advice += f" 💧中等水分需求：按計劃灌溉。"
    else:
        advice += f" 💧低水分需求：可適當減少灌溉。"
    
    # 土壤特定建議
    if soil_type == "sandy":
        advice += " 🌱沙土保水性差，建議分多次少量灌溉。"
    elif soil_type == "clay":
        advice += " 🌱黏土排水性差，注意避免過度灌溉。"
    
    # 季節建議
    if season == "summer":
        advice += " ☀️夏季高溫，注意避開中午時段灌溉。"
    elif season == "winter":
        advice += " ❄️冬季低溫，建議在上午較暖時灌溉。"
    
    return advice

def predict_irrigation_schedule(crop_id, inputs, days=7):
    """修正的未來灌溉計劃預測"""
    schedule = []
    current_soil_moisture = inputs['soil_moisture']
    
    for day in range(1, days + 1):
        # 更真實的土壤水分變化模型
        # 每日自然蒸散減少
        daily_et = 3.0  # 假設每日蒸散3mm
        moisture_loss = daily_et * 0.5  # 轉換為濕度百分比
        
        # 降雨影響 (只有第一天考慮輸入的降雨量)
        rain_effect = inputs['rainfall'] * 0.1 if day == 1 else 0
        
        # 灌溉影響 (根據預測決定)
        irrigation_effect = 0
        if current_soil_moisture - moisture_loss + rain_effect < 20:
            irrigation_effect = 8  # 如果太乾，灌溉會增加濕度
        
        predicted_moisture = current_soil_moisture - moisture_loss + rain_effect + irrigation_effect
        
        # 決定灌溉行動
        if predicted_moisture < 18:
            action = "需要灌溉"
            reason = "土壤濕度過低"
            irrigation_effect = 8  # 實際執行灌溉
            predicted_moisture += irrigation_effect
        elif predicted_moisture < 22:
            action = "考慮灌溉" 
            reason = "土壤濕度偏低"
        else:
            action = "無需灌溉"
            reason = "土壤濕度充足"
        
        schedule.append({
            "day": day,
            "predicted_moisture": round(predicted_moisture, 1),
            "action": action,
            "reason": reason,
            "recommended_water": 500 if action == "需要灌溉" else (300 if action == "考慮灌溉" else 0)
        })
        
        current_soil_moisture = predicted_moisture
    
    return schedule

def recommend_irrigation(crop_data, crop_id, inputs):
    """整合所有邏輯回傳完整建議"""
    crop = next(c for c in crop_data if c["id"] == crop_id)
    
    # 計算環境適宜度
    index = irrigation_index(crop, inputs)
    level, level_desc = irrigation_level(index)
    
    # 獲取各種校正係數
    season_data = get_seasonal_adjustment(datetime.now().month)
    soil_correction = soil_type_correction(inputs.get('soil_type', 'loamy'))
    growth_correction = growth_stage_adjustment(crop, inputs.get('growth_stage', 'vegetative'))
    
    # 水分平衡計算
    net_irrigation, et, effective_rain = water_balance_model(crop, inputs, season_data)
    
    # 灌溉推薦
    times, water_per_m2, total_water, fertilizer_ec = advanced_irrigation_recommendation(
        crop, inputs['area'], inputs['ec'], level, net_irrigation, 
        soil_correction, season_data, growth_correction
    )
    
    # 詳細建議
    detailed_advice = get_detailed_advice(crop, index, level, inputs.get('soil_type', 'loamy'), season_data['season'], net_irrigation)
    
    # 適宜度等級描述
    suitability_levels = {
        (0.0, 0.3): "較差",
        (0.3, 0.5): "稍差", 
        (0.5, 0.7): "一般",
        (0.7, 0.85): "良好",
        (0.85, 1.0): "優秀"
    }
    
    suitability_desc = "未知"
    for range_val, desc in suitability_levels.items():
        if range_val[0] <= index < range_val[1]:
            suitability_desc = desc
            break

    return {
        "作物": crop["name"],
        "環境適宜度": round(index, 3),
        "適宜度等級": suitability_desc,
        "灌溉等級": f"{level} ({level_desc})",
        "建議灌溉次數": times,
        "每次水量(cc)": round(water_per_m2, 0),
        "每日總水量(cc)": round(total_water, 0),
        "肥料指數": round(fertilizer_ec, 2),
        "土壤校正係數": round(soil_correction['water_multiplier'], 2),
        "季節校正係數": round(season_data['water_multiplier'], 2),
        "生長階段校正": round(growth_correction['water_multiplier'], 2),
        "蒸散量(mm/天)": round(et, 2),
        "淨灌溉需求(mm)": round(net_irrigation, 2),
        "說明": crop["notes"],
        "詳細建議": detailed_advice
    }