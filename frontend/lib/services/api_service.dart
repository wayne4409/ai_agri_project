import 'dart:convert';
import 'package:http/http.dart' as http;
import 'dart:math'; // 用於模擬數據

class ApiService {
  // 您的 NestJS 服務器地址
  static const String baseUrl = 'http://localhost:3000/api';

  // --- 作物推薦 API (V3 - 混合系統) ---
  static Future<Map<String, dynamic>> getCropRecommendations({
    // ✅ 接受可為空 (nullable) 的 double
    double? soil_moisture,
    double? ec,
    double? air_humidity,
    double? rainfall,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/crop/recommend'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        // ✅ 會正確地將 null 值傳遞
        'soil_moisture': soil_moisture,
        'ec': ec,
        'air_humidity': air_humidity,
        'rainfall': rainfall,
      }),
    );

    if (resp.statusCode == 200 || resp.statusCode == 201) {
      final data = jsonDecode(utf8.decode(resp.bodyBytes)); // 處理中文亂碼
      return data;
    } else {
       try {
         final error = jsonDecode(utf8.decode(resp.bodyBytes)); // 處理中文亂碼
         throw Exception('伺服器錯誤: ${error['message'] ?? resp.body}');
      } catch(e) {
         throw Exception('伺服器錯誤 (${resp.statusCode}): ${resp.body}');
      }
    }
  }

  // --- 價格預測 API (保持模擬資料) ---
  static Future<Map<String, dynamic>> getPricePrediction({
    required String cropName,
  }) async {
    // 模擬網路延遲
    await Future.delayed(const Duration(seconds: 1));

    // 產生 30 天的模擬數據 (使用 sin 函數)
    final Random rand = Random();
    final List<String> dates = [];
    final List<double> prices = [];
    double basePrice = 50.0;
    
    // 根據作物名稱給一個不同的基礎價格
    switch(cropName) {
      case '玉米': basePrice = 70.0; break;
      case '高麗菜': basePrice = 40.0; break;
      case '番茄': basePrice = 90.0; break;
      default: basePrice = 60.0;
    }

    for (int i = 0; i < 30; i++) {
      final date = DateTime.now().add(Duration(days: i));
      dates.add('${date.month.toString().padLeft(2,'0')}/${date.day.toString().padLeft(2,'0')}');
      
      // 模擬價格波動
      double price = basePrice + (sin(i * 0.5) * 15) + (rand.nextDouble() * 5);
      prices.add(price.clamp(20, 150)); // 確保價格在 20-150 之間
    }
    
    return {
      'dates': dates,
      'prices': prices,
    };
  }


  // --- 產銷履歷 API (保持不變) ---
  static Future<Map<String, dynamic>> createStory({
    required String title,
    required String content,
    String? imageUrl,
    required String farmerId,
    required String cropId,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/stories'), // 呼叫 /api/stories
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'title': title,
        'content': content,
        'imageUrl': imageUrl,
        'farmerId': farmerId,
        'cropId': cropId,
      }),
    );

    if (resp.statusCode == 201) { // 201 Created
      return jsonDecode(utf8.decode(resp.bodyBytes));
    } else {
       try {
         final error = jsonDecode(utf8.decode(resp.bodyBytes));
         throw Exception('伺服器錯誤: ${error['message'] ?? resp.body}');
      } catch(e) {
         throw Exception('伺服器錯誤 (${resp.statusCode}): ${resp.body}');
      }
    }
  }

  static Future<Map<String, dynamic>> getStoryById(String id) async {
    final resp = await http.get(
      Uri.parse('$baseUrl/stories/$id'), // 呼叫 /api/stories/UUID
    );

    if (resp.statusCode == 200) {
      return jsonDecode(utf8.decode(resp.bodyBytes));
    } else {
       try {
         final error = jsonDecode(utf8.decode(resp.bodyBytes));
         throw Exception('伺服器錯誤: ${error['message'] ?? resp.body}');
      } catch(e) {
         throw Exception('伺服器錯誤 (${resp.statusCode}): ${resp.body}');
      }
    }
  }
}