import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'http://localhost:3000/api';

  static Future<Map<String, dynamic>> getCropRecommendations({
    required List<double> temperatureRange,
    required List<double> humidityRange,
    required List<double> rainfallRange,
    required List<double> phRange,
    required List<double> sunlightRange,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/crop/recommend'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'temperature_range': temperatureRange,
        'humidity_range': humidityRange,
        'rainfall_range': rainfallRange,
        'ph_range': phRange,
        'sunlight_range': sunlightRange,
      }),
    );

    if (resp.statusCode == 200 || resp.statusCode == 201) {
      final data = jsonDecode(resp.body);
      return data;
    } else {
      throw Exception('Server error: ${resp.statusCode}');
    }
  }
}
