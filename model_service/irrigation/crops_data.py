# crops_data.py
crops = [
    {
        "id": "tomato",
        "name": "番茄",
        "factors": {
            "soil_moisture": [16, 20, 28, 32],
            "ec": [1.2, 1.8, 2.8, 3.5],
            "air_humidity": [45, 55, 75, 85],
            "rainfall": [5, 15, 35, 55],
            "temperature": [18, 22, 28, 32]
        },
        "weights": [0.35, 0.25, 0.15, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "fruiting": {"water_multiplier": 1.3, "ec_multiplier": 1.2}
        },
        "kc_values": {
            "initial": 0.6, "mid": 1.15, "late": 0.8 
        },
        "notes": "果實成熟期需稍乾旱以提升糖度，EC需求較高",
        "max_water_capacity": 800
    },
    {
        "id": "cucumber",
        "name": "小黃瓜/胡瓜",
        "factors": {
            "soil_moisture": [20, 25, 35, 40],
            "ec": [1.0, 1.7, 2.5, 3.0],
            "air_humidity": [65, 70, 90, 95],
            "rainfall": [20, 30, 50, 80],
            "temperature": [20, 25, 30, 35]
        },
        "weights": [0.35, 0.20, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.3, "ec_multiplier": 1.2},
            "fruiting": {"water_multiplier": 1.4, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.6, "mid": 1.0, "late": 0.8
        },
        "notes": "對水分需求高，空氣濕度不足易導致果實畸形",
        "max_water_capacity": 1000
    },
    {
        "id": "pepper",
        "name": "甜椒/彩椒",
        "factors": {
            "soil_moisture": [18, 22, 30, 35],
            "ec": [1.0, 1.5, 2.5, 3.0],
            "air_humidity": [50, 60, 70, 80],
            "rainfall": [10, 20, 40, 60],
            "temperature": [18, 22, 28, 32]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "fruiting": {"water_multiplier": 1.3, "ec_multiplier": 1.2}
        },
        "kc_values": {
            "initial": 0.6, "mid": 1.05, "late": 0.75
        },
        "notes": "對空氣濕度較敏感，濕度過高易引發病害",
        "max_water_capacity": 700
    },
    {
        "id": "eggplant",
        "name": "茄子",
        "factors": {
            "soil_moisture": [18, 23, 33, 38],
            "ec": [1.2, 1.8, 2.8, 3.5],
            "air_humidity": [55, 65, 80, 85],
            "rainfall": [15, 25, 45, 70],
            "temperature": [20, 25, 30, 35]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "fruiting": {"water_multiplier": 1.3, "ec_multiplier": 1.2}
        },
        "kc_values": {
            "initial": 0.6, "mid": 1.1, "late": 0.8
        },
        "notes": "較耐熱，土壤濕度需求略高於番茄",
        "max_water_capacity": 850
    },
    {
        "id": "lettuce",
        "name": "萵苣/生菜",
        "factors": {
            "soil_moisture": [17, 22, 32, 37],
            "ec": [0.5, 0.9, 1.6, 2.1],
            "air_humidity": [55, 65, 85, 90],
            "rainfall": [10, 20, 40, 65],
            "temperature": [15, 18, 24, 28]
        },
        "weights": [0.30, 0.20, 0.25, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "mature": {"water_multiplier": 1.1, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.0, "late": 0.95
        },
        "notes": "葉菜類，對EC需求較低，喜涼爽濕潤",
        "max_water_capacity": 600
    },
    {
        "id": "cabbage",
        "name": "高麗菜",
        "factors": {
            "soil_moisture": [15, 20, 30, 35],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [55, 60, 80, 85],
            "rainfall": [10, 20, 40, 60],
            "temperature": [15, 18, 24, 28]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "heading": {"water_multiplier": 1.3, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.05, "late": 0.9
        },
        "notes": "結球期需水分穩定",
        "max_water_capacity": 750
    },
    {
        "id": "bokchoy",
        "name": "青江菜",
        "factors": {
            "soil_moisture": [18, 25, 35, 40],
            "ec": [0.6, 1.0, 1.8, 2.2],
            "air_humidity": [60, 65, 85, 90],
            "rainfall": [15, 25, 45, 70],
            "temperature": [15, 20, 26, 30]
        },
        "weights": [0.30, 0.20, 0.25, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "mature": {"water_multiplier": 1.1, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.0, "late": 0.9
        },
        "notes": "生長快速，對水分需求較高",
        "max_water_capacity": 650
    },
    {
        "id": "spinach",
        "name": "菠菜",
        "factors": {
            "soil_moisture": [20, 25, 35, 40],
            "ec": [0.8, 1.3, 2.0, 2.5],
            "air_humidity": [60, 70, 85, 90],
            "rainfall": [15, 25, 45, 70],
            "temperature": [10, 15, 22, 26]
        },
        "weights": [0.30, 0.20, 0.25, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "mature": {"water_multiplier": 1.1, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.0, "late": 0.9
        },
        "notes": "喜冷涼濕潤，不耐乾旱",
        "max_water_capacity": 700
    },
    {
        "id": "kale",
        "name": "羽衣甘藍",
        "factors": {
            "soil_moisture": [16, 22, 32, 38],
            "ec": [0.8, 1.3, 1.9, 2.5],
            "air_humidity": [55, 60, 80, 85],
            "rainfall": [15, 25, 45, 65],
            "temperature": [10, 15, 22, 26]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "mature": {"water_multiplier": 1.1, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.0, "late": 0.9
        },
        "notes": "較耐寒，對環境適應性較強",
        "max_water_capacity": 600
    },
    {
        "id": "radish",
        "name": "白蘿蔔",
        "factors": {
            "soil_moisture": [14, 20, 32, 38],
            "ec": [0.7, 1.1, 2.0, 2.6],
            "air_humidity": [50, 60, 80, 90],
            "rainfall": [8, 18, 38, 60],
            "temperature": [15, 18, 24, 28]
        },
        "weights": [0.35, 0.20, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "root_bulking": {"water_multiplier": 1.2, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.05, "late": 0.85
        },
        "notes": "肉質根膨大期需水分充足但不過濕",
        "max_water_capacity": 800
    },
    {
        "id": "carrot",
        "name": "紅蘿蔔",
        "factors": {
            "soil_moisture": [15, 20, 30, 35],
            "ec": [0.5, 1.0, 1.8, 2.3],
            "air_humidity": [55, 65, 80, 85],
            "rainfall": [10, 20, 40, 60],
            "temperature": [15, 18, 24, 28]
        },
        "weights": [0.35, 0.20, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "root_bulking": {"water_multiplier": 1.2, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.05, "late": 0.85
        },
        "notes": "土壤濕度需穩定，劇烈變化易導致裂根",
        "max_water_capacity": 750
    },
    {
        "id": "onion",
        "name": "洋蔥",
        "factors": {
            "soil_moisture": [14, 20, 28, 34],
            "ec": [0.6, 0.9, 1.3, 1.8],
            "air_humidity": [50, 55, 75, 85],
            "rainfall": [15, 25, 45, 55],
            "temperature": [15, 20, 26, 30]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "bulbing": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "mature": {"water_multiplier": 0.6, "ec_multiplier": 0.8}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.05, "late": 0.75
        },
        "notes": "鱗莖膨大期需水，成熟期需乾燥",
        "max_water_capacity": 600
    },
    {
        "id": "garlic",
        "name": "大蒜",
        "factors": {
            "soil_moisture": [14, 20, 28, 34],
            "ec": [0.8, 1.2, 1.8, 2.4],
            "air_humidity": [50, 55, 75, 85],
            "rainfall": [15, 25, 45, 55],
            "temperature": [15, 20, 26, 30]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "bulbing": {"water_multiplier": 1.1, "ec_multiplier": 1.1},
            "mature": {"water_multiplier": 0.5, "ec_multiplier": 0.7}
        },
        "kc_values": {
            "initial": 0.7, "mid": 1.0, "late": 0.65
        },
        "notes": "耐旱性較好，生長后期宜乾燥",
        "max_water_capacity": 550
    },
    {
        "id": "potato",
        "name": "馬鈴薯",
        "factors": {
            "soil_moisture": [18, 25, 35, 40],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [65, 75, 85, 90],
            "rainfall": [20, 30, 50, 80],
            "temperature": [15, 18, 22, 26]
        },
        "weights": [0.35, 0.20, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "tuber_initiation": {"water_multiplier": 1.3, "ec_multiplier": 1.1},
            "tuber_bulking": {"water_multiplier": 1.4, "ec_multiplier": 1.2},
            "mature": {"water_multiplier": 0.7, "ec_multiplier": 0.8}
        },
        "kc_values": {
            "initial": 0.5, "mid": 1.15, "late": 0.75
        },
        "notes": "塊莖膨大期需水高峰，後期需減少供水",
        "max_water_capacity": 900
    },
    {
        "id": "sweetpotato",
        "name": "地瓜",
        "factors": {
            "soil_moisture": [16, 22, 30, 36],
            "ec": [1.0, 1.5, 2.2, 2.8],
            "air_humidity": [55, 60, 80, 85],
            "rainfall": [20, 30, 45, 55],
            "temperature": [20, 25, 30, 35]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.8, "ec_multiplier": 0.7},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "root_bulking": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "mature": {"water_multiplier": 0.6, "ec_multiplier": 0.8}
        },
        "kc_values": {
            "initial": 0.6, "mid": 1.1, "late": 0.7
        },
        "notes": "耐旱性較好，但不耐澇",
        "max_water_capacity": 700
    },
    {
        "id": "corn",
        "name": "玉米",
        "factors": {
            "soil_moisture": [15, 20, 32, 38],
            "ec": [0.8, 1.2, 2.5, 3.0],
            "air_humidity": [50, 60, 80, 85],
            "rainfall": [15, 25, 50, 75],
            "temperature": [18, 22, 30, 35]
        },
        "weights": [0.35, 0.25, 0.15, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "tasseling": {"water_multiplier": 1.4, "ec_multiplier": 1.2},
            "grain_fill": {"water_multiplier": 1.2, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.3, "mid": 1.2, "late": 0.6
        },
        "notes": "抽穗至授粉期為水分關鍵期",
        "max_water_capacity": 950
    },
    {
        "id": "rice",
        "name": "水稻",
        "factors": {
            "soil_moisture": [25, 30, 40, 45],
            "ec": [0.8, 1.0, 2.0, 2.5],
            "air_humidity": [70, 75, 90, 95],
            "rainfall": [30, 50, 100, 150],
            "temperature": [22, 26, 32, 36]
        },
        "weights": [0.40, 0.15, 0.15, 0.20, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 1.2, "ec_multiplier": 0.9},
            "vegetative": {"water_multiplier": 1.5, "ec_multiplier": 1.0},
            "reproductive": {"water_multiplier": 1.8, "ec_multiplier": 1.1},
            "ripening": {"water_multiplier": 1.2, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 1.1, "mid": 1.2, "late": 0.9
        },
        "notes": "水生作物，土壤濕度權重極高",
        "max_water_capacity": 2000
    },
    {
        "id": "wheat",
        "name": "小麥",
        "factors": {
            "soil_moisture": [12, 18, 28, 34],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [40, 50, 70, 80],
            "rainfall": [10, 20, 40, 60],
            "temperature": [10, 15, 22, 26]
        },
        "weights": [0.30, 0.20, 0.20, 0.20, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "tillering": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "stem_elongation": {"water_multiplier": 1.3, "ec_multiplier": 1.1},
            "heading": {"water_multiplier": 1.4, "ec_multiplier": 1.2},
            "ripening": {"water_multiplier": 0.6, "ec_multiplier": 0.8}
        },
        "kc_values": {
            "initial": 0.4, "mid": 1.15, "late": 0.3
        },
        "notes": "耐旱性佳，拔節至抽穗期對水分敏感",
        "max_water_capacity": 600
    },
    {
        "id": "soybean",
        "name": "黃豆",
        "factors": {
            "soil_moisture": [15, 20, 30, 35],
            "ec": [0.5, 1.0, 1.8, 2.3],
            "air_humidity": [55, 65, 80, 85],
            "rainfall": [15, 25, 50, 75],
            "temperature": [18, 22, 28, 32]
        },
        "weights": [0.30, 0.20, 0.20, 0.20, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.3, "ec_multiplier": 1.1},
            "pod_fill": {"water_multiplier": 1.4, "ec_multiplier": 1.2}
        },
        "kc_values": {
            "initial": 0.4, "mid": 1.15, "late": 0.5
        },
        "notes": "開花結莢期需水分充足",
        "max_water_capacity": 750
    },
    {
        "id": "citrus",
        "name": "柑橘",
        "factors": {
            "soil_moisture": [18, 25, 35, 45],
            "ec": [1.0, 1.5, 2.5, 3.5],
            "air_humidity": [50, 60, 75, 85],
            "rainfall": [50, 80, 120, 180],
            "temperature": [15, 20, 30, 35]
        },
        "weights": [0.30, 0.25, 0.15, 0.20, 0.10],
        "growth_stages": {
            "dormant": {"water_multiplier": 0.6, "ec_multiplier": 0.8},
            "flowering": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "fruit_set": {"water_multiplier": 1.3, "ec_multiplier": 1.2},
            "fruit_growth": {"water_multiplier": 1.4, "ec_multiplier": 1.1},
            "ripening": {"water_multiplier": 1.0, "ec_multiplier": 1.0}
        },
        "kc_values": {
            "initial": 0.7, "mid": 0.85, "late": 0.75
        },
        "notes": "果樹類，對排水要求高",
        "max_water_capacity": 1200
    },
    {
        "id": "barley",
        "name": "大麥",
        "factors": {
            "soil_moisture": [12, 18, 28, 34],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [40, 45, 65, 75],
            "rainfall": [10, 20, 40, 55],
            "temperature": [10, 15, 22, 26]
        },
        "weights": [0.30, 0.20, 0.20, 0.20, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.6, "ec_multiplier": 0.8},
            "tillering": {"water_multiplier": 0.9, "ec_multiplier": 1.0},
            "stem_elongation": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "heading": {"water_multiplier": 1.3, "ec_multiplier": 1.2},
            "ripening": {"water_multiplier": 0.5, "ec_multiplier": 0.7}
        },
        "kc_values": {
            "initial": 0.3, "mid": 1.1, "late": 0.25
        },
        "notes": "耐旱性比小麥更好",
        "max_water_capacity": 550
    },
    {
        "id": "sugarbeet",
        "name": "甜菜",
        "factors": {
            "soil_moisture": [16, 22, 30, 36],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [45, 50, 70, 80],
            "rainfall": [10, 20, 40, 55],
            "temperature": [15, 18, 24, 28]
        },
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "root_bulking": {"water_multiplier": 1.3, "ec_multiplier": 1.1},
            "mature": {"water_multiplier": 0.8, "ec_multiplier": 0.9}
        },
        "kc_values": {
            "initial": 0.5, "mid": 1.2, "late": 0.7
        },
        "notes": "塊根作物，生長中期需肥水充足",
        "max_water_capacity": 800
    },
    {
        "id": "grape",
        "name": "葡萄",
        "factors": {
            "soil_moisture": [10, 15, 25, 30],
            "ec": [0.8, 1.2, 2.0, 2.5],
            "air_humidity": [40, 50, 70, 80],
            "rainfall": [5, 10, 30, 50],
            "temperature": [15, 20, 30, 35]
        },
        "weights": [0.25, 0.25, 0.20, 0.20, 0.10],
        "growth_stages": {
            "dormant": {"water_multiplier": 0.4, "ec_multiplier": 0.7},
            "budbreak": {"water_multiplier": 0.8, "ec_multiplier": 0.9},
            "flowering": {"water_multiplier": 1.1, "ec_multiplier": 1.0},
            "fruit_set": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "veraison": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "harvest": {"water_multiplier": 0.6, "ec_multiplier": 0.8}
        },
        "kc_values": {
            "initial": 0.3, "mid": 0.7, "late": 0.45
        },
        "notes": "耐旱性強，成熟期多雨易導致裂果",
        "max_water_capacity": 500
    },
    {
        "id": "peanut",
        "name": "花生",
        "factors": {
            "soil_moisture": [14, 20, 30, 36],
            "ec": [0.5, 1.0, 1.8, 2.3],
            "air_humidity": [50, 55, 75, 85],
            "rainfall": [15, 25, 45, 60],
            "temperature": [20, 25, 30, 35]
        },
        "weights": [0.30, 0.20, 0.20, 0.20, 0.10],
        "growth_stages": {
            "seedling": {"water_multiplier": 0.7, "ec_multiplier": 0.8},
            "vegetative": {"water_multiplier": 1.0, "ec_multiplier": 1.0},
            "flowering": {"water_multiplier": 1.2, "ec_multiplier": 1.1},
            "pegging": {"water_multiplier": 1.3, "ec_multiplier": 1.2},
            "pod_fill": {"water_multiplier": 1.4, "ec_multiplier": 1.1}
        },
        "kc_values": {
            "initial": 0.5, "mid": 1.1, "late": 0.6
        },
        "notes": "結莢期需鈣質充足，耐旱性較好",
        "max_water_capacity": 700
    }
]

# 土壤類型資料
SOIL_TYPES = {
    "sandy": {"water_holding": 0.3, "drainage": 1.3, "fertility": 0.8},
    "clay": {"water_holding": 1.4, "drainage": 0.6, "fertility": 1.2},
    "loamy": {"water_holding": 1.0, "drainage": 1.0, "fertility": 1.0},
    "silty": {"water_holding": 1.2, "drainage": 0.8, "fertility": 1.1}
}