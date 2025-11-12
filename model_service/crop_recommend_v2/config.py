# 各環境因子權重（加總可不等於1，程式會自動正規化）
WEIGHTS = {
    "soil_moisture": 0.4,   # 土壤濕度
    "ec": 0.25,              # 電導度
    "air_humidity": 0.1,    # 空氣濕度
    "rainfall": 0.25         # 降雨量
}

# （可選）顯示控制：是否輸出詳細因子分數
SHOW_DETAIL = True
