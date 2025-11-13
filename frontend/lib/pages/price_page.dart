// frontend/lib/pages/price_page.dart (V2 - 最終串接版)

import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';
// ✅ [修改] 導入 PriceForecastItem (它現在位於 price_chart.dart 中)
import 'price_chart.dart';

class PricePage extends StatefulWidget {
  const PricePage({super.key});

  @override
  State<PricePage> createState() => _PricePageState();
}

class _PricePageState extends State<PricePage> {
  final _formKey = GlobalKey<FormState>();

  // 用於儲存從 API 獲取的作物列表
  List<String> _availableCrops = [];
  bool _isListLoading = true; // 是否正在載入作物列表
  String? _listError; // 載入列表時的錯誤

  String? _selectedCrop;
  bool _isLoading = false; // 是否正在載入預測

  // ✅ [修改] 儲存 "新格式" 的預測結果
  List<PriceForecastItem>? _forecastData;
  String? _predictionError; // 預測時的錯誤

  @override
  void initState() {
    super.initState();
    _loadAvailableCrops();
  }

  Future<void> _loadAvailableCrops() async {
    try {
      final crops = await ApiService.getAvailablePriceCrops();
      if (mounted) {
        setState(() {
          _availableCrops = crops;
          _isListLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _listError = "無法載入作物列表: $e";
          _isListLoading = false;
        });
      }
    }
  }

  Future<void> _getPricePrediction() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() {
      _isLoading = true;
      _forecastData = null; // 清除舊圖表
      _predictionError = null; // 清除舊錯誤
    });

    try {
      // 呼叫 API Service 中的真實函式
      final data = await ApiService.getPriceForecast(cropName: _selectedCrop!);

      // ✅ [修改] 資料轉換 (V2)
      // data 結構為: {"crop_name": "...", "forecast": [...]}
      final forecastList = (data['forecast'] as List);
      
      // 將 JSON Map 列表轉換為 PriceForecastItem 物件列表
      final parsedForecast = forecastList
          .map((item) => PriceForecastItem.fromJson(item as Map<String, dynamic>))
          .toList();

      setState(() {
        _forecastData = parsedForecast;
      });

    } catch (e) {
      if (mounted) {
        setState(() {
          _predictionError = "預測失敗: $e";
        });
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('市場價格預測 (XGBoost) 📈'),
        backgroundColor: Colors.white,
        elevation: 1,
      ),
      body: SingleChildScrollView(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 800),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Card(
                    elevation: 2,
                    child: Padding(
                      padding: const EdgeInsets.all(20.0),
                      child: Form(
                        key: _formKey,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '選擇作物',
                              style: Theme.of(context)
                                  .textTheme
                                  .headlineSmall
                                  ?.copyWith(
                                    fontWeight: FontWeight.bold,
                                    color: Colors.green.shade800,
                                  ),
                            ),
                            const SizedBox(height: 24),
                            // 作物下拉選單 (使用動態列表)
                            DropdownButtonFormField<String>(
                              value: _selectedCrop,
                              hint: Text(
                                _isListLoading ? '正在載入作物列表...' : 
                                _listError != null ? '載入失敗' : 
                                '請選擇一種作物...',
                              ),
                              decoration: InputDecoration(
                                labelText: '作物',
                                prefixIcon: _isListLoading 
                                  ? const Padding(
                                      padding: EdgeInsets.all(12.0),
                                      child: SizedBox(
                                        height: 24, 
                                        width: 24, 
                                        child: CircularProgressIndicator(strokeWidth: 2)
                                      ),
                                    )
                                  : const Icon(Icons.grass_outlined),
                                errorText: _listError,
                              ),
                              items: _isListLoading || _listError != null
                                  ? []
                                  : _availableCrops.map((String crop) {
                                      return DropdownMenuItem<String>(
                                        value: crop,
                                        child: Text(crop),
                                      );
                                    }).toList(),
                              onChanged: _isListLoading ? null : (newValue) {
                                setState(() {
                                  _selectedCrop = newValue;
                                });
                              },
                              validator: (value) =>
                                  value == null ? '請選擇作物' : null,
                            ),
                            const SizedBox(height: 24),
                            ElevatedButton.icon(
                              icon: const Icon(Icons.show_chart_outlined),
                              label: const Text('預測未來 7 天趨勢'),
                              onPressed: _isLoading ? null : _getPricePrediction,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 32),

                  // 預測結果區塊
                  if (_isLoading)
                    const Center(child: CircularProgressIndicator())
                  else if (_predictionError != null)
                    Center(
                      child: Card(
                        color: Colors.red[50],
                        child: Padding(
                          padding: const EdgeInsets.all(16.0),
                          child: Text(
                            _predictionError!, 
                            style: const TextStyle(color: Colors.red)
                          ),
                        ),
                      ),
                    )
                  // ✅ [修改] 檢查 _forecastData
                  else if (_forecastData != null)
                    Card(
                      elevation: 2,
                      child: Padding(
                        padding: const EdgeInsets.all(20.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '$_selectedCrop - 未來 7 天趨勢預測',
                              style: Theme.of(context)
                                  .textTheme
                                  .headlineSmall
                                  ?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                            ),
                            const SizedBox(height: 20),
                            // ✅ [修改] 傳遞新格式的資料
                            PriceChart(
                              forecast: _forecastData!,
                            )
                          ],
                        ),
                      ),
                    )
                  else
                    const Center(
                      child: Text(
                        '請選擇作物並點擊按鈕 📊',
                        style: TextStyle(fontSize: 16, color: Colors.black54),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}