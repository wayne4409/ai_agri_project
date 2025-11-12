import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';
import 'price_chart.dart'; // 匯入簡易版圖表

class PricePage extends StatefulWidget {
  const PricePage({super.key});

  @override
  State<PricePage> createState() => _PricePageState();
}

class _PricePageState extends State<PricePage> {
  final _formKey = GlobalKey<FormState>();
  
  // 復原為靜態的作物清單
  final List<String> _supportedCrops = [
    '玉米', '高麗菜', '番茄', '絲瓜', '胡蘿蔔', '菠菜'
  ];
  String? _selectedCrop;
  bool _isLoading = false;
  
  // 儲存模擬預測結果
  Map<String, dynamic>? _predictionData;

  Future<void> _getPricePrediction() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() {
      _isLoading = true;
      _predictionData = null; // 清除舊圖表
    });

    try {
      // 呼叫 API Service 中的模擬函式
      final data = await ApiService.getPricePrediction(cropName: _selectedCrop!);
      
      setState(() {
        _predictionData = data;
      });

    } catch (e) {
      if(mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('發生錯誤：$e')),
        );
      }
    } finally {
      if(mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('市場價格預測 (模擬) 📈'),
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
                              '選擇作物 (模擬)',
                              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                                    fontWeight: FontWeight.bold,
                                    color: Colors.green.shade800,
                                  ),
                            ),
                            const SizedBox(height: 24),
                            // 作物下拉選單 (使用靜態列表)
                            DropdownButtonFormField<String>(
                              value: _selectedCrop,
                              hint: const Text('請選擇一種作物...'),
                              decoration: const InputDecoration(
                                labelText: '作物',
                                prefixIcon: Icon(Icons.grass_outlined),
                              ),
                              items: _supportedCrops.map((String crop) {
                                return DropdownMenuItem<String>(
                                  value: crop,
                                  child: Text(crop),
                                );
                              }).toList(),
                              onChanged: (newValue) {
                                setState(() {
                                  _selectedCrop = newValue;
                                });
                              },
                              validator: (value) => value == null ? '請選擇作物' : null,
                            ),
                            const SizedBox(height: 24),
                            ElevatedButton.icon(
                              icon: const Icon(Icons.show_chart_outlined),
                              label: const Text('預測未來 30 天價格'),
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
                  else if (_predictionData != null)
                    Card(
                      elevation: 2,
                      child: Padding(
                        padding: const EdgeInsets.all(20.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '$_selectedCrop - 未來 30 天價格預測 (模擬)',
                              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                            ),
                            const SizedBox(height: 20),
                            // 顯示一個圖表
                            PriceChart(
                              dates: (_predictionData!['dates'] as List).cast<String>(),
                              prices: (_predictionData!['prices'] as List).cast<double>(),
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