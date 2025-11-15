// frontend/lib/services/api_service.dart (已更新)

import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  // 您的 NestJS 服務器地址
  static const String baseUrl = 'http://localhost:3000/api';

  // --- 統一的錯誤處理 ---
  static Exception _handleError(http.Response resp) {
    try {
      final error = jsonDecode(utf8.decode(resp.bodyBytes));
      return Exception('伺服器錯誤: ${error['message'] ?? resp.body}');
    } catch (e) {
      return Exception('伺服器錯誤 (${resp.statusCode}): ${resp.body}');
    }
  }

  // --- 作物推薦 API (V3 - 混合系統) ---
  static Future<Map<String, dynamic>> getCropRecommendations({
    double? soil_moisture,
    double? ec,
    double? air_humidity,
    double? rainfall,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/crop/recommend'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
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
      throw _handleError(resp);
    }
  }

  // --- 價格預測 API：獲取作物列表 ---
  static Future<List<String>> getAvailablePriceCrops() async {
    final resp = await http.get(
      Uri.parse('$baseUrl/crop/prices'),
      headers: {'Content-Type': 'application/json'},
    );

    if (resp.statusCode == 200) {
      final data = jsonDecode(utf8.decode(resp.bodyBytes));
      final crops = (data['available_crops'] as List).cast<String>();
      return crops;
    } else {
      throw _handleError(resp);
    }
  }

  // --- 價格預測 API：獲取真實預測資料 ---
  static Future<Map<String, dynamic>> getPriceForecast({
    required String cropName,
  }) async {
    final uri = Uri.parse('$baseUrl/crop/prices')
        .replace(queryParameters: {'crop': cropName});

    final resp = await http.get(
      uri,
      headers: {'Content-Type': 'application/json'},
    );

    if (resp.statusCode == 200) {
      final data = jsonDecode(utf8.decode(resp.bodyBytes));
      return data;
    } else {
      throw _handleError(resp);
    }
  }

  // --- ✅ [新增] V3 灌溉決策 API ---
  static Future<Map<String, dynamic>> getIrrigationAdvice({
    // DTO 中的所有 9 個欄位
    required String cropId,
    required double soilMoisture,
    required double ec,
    required String soilType,
    required double airHumidity,
    required double rainfall,
    required double area,
    required double temperature,
    required String growthStage,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/crop/irrigation'), // 呼叫 /api/crop/irrigation
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'crop_id': cropId,
        'soil_moisture': soilMoisture,
        'ec': ec,
        'soil_type': soilType,
        'air_humidity': airHumidity,
        'rainfall': rainfall,
        'area': area,
        'temperature': temperature,
        'growth_stage': growthStage,
      }),
    );

    if (resp.statusCode == 200) {
      return jsonDecode(utf8.decode(resp.bodyBytes));
    } else {
      throw _handleError(resp);
    }
  }
  static Future<Map<String, dynamic>> getLlmOnlyAdvice({
    // 這裡我們傳遞 cropName
    required String cropName,
    required double soilMoisture,
    required double ec,
    required String soilType,
    required double airHumidity,
    required double rainfall,
    required double area,
    required double temperature,
    required String growthStage,
  }) async {
    // 呼叫 NestJS 的新端點
    final resp = await http.post(
      Uri.parse('$baseUrl/crop/llm-only-advice'), 
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'crop_id': cropName, // 後端 DTO 欄位名稱是 'crop_id'
        'soil_moisture': soilMoisture,
        'ec': ec,
        'soil_type': soilType,
        'air_humidity': airHumidity,
        'rainfall': rainfall,
        'area': area,
        'temperature': temperature,
        'growth_stage': growthStage,
      }),
    );

    if (resp.statusCode == 200) {
      // { "times_per_day": ..., "morning_cc_per_m2": ..., "notes": ... }
      return jsonDecode(utf8.decode(resp.bodyBytes));
    } else {
      throw _handleError(resp);
    }
  }
}