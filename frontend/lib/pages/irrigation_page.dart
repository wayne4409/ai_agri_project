// frontend/lib/pages/irrigation_page.dart (修正版)

import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class IrrigationPage extends StatefulWidget {
  const IrrigationPage({super.key});

  @override
  State<IrrigationPage> createState() => _IrrigationPageState();
}

class _IrrigationPageState extends State<IrrigationPage> {
  final _formKey = GlobalKey<FormState>();

  // --- Form Controllers ---
  final _soilMoistureC = TextEditingController();
  final _ecC = TextEditingController();
  final _airHumidityC = TextEditingController();
  final _rainfallC = TextEditingController();
  final _areaC = TextEditingController();
  final _temperatureC = TextEditingController();

  // --- Dropdown Selections ---
  String? _selectedCropId;
  String? _selectedSoilType;
  String? _selectedGrowthStage;

  // --- API State ---
  bool _isLoading = false;
  Map<String, dynamic>? _apiResponse;
  String? _apiError;

  // --- Dropdown Options (來自您的 crops_data.py) ---
  final Map<String, String> _cropOptions = {
    'tomato': '番茄',
    'cucumber': '小黃瓜',
    'pepper': '甜椒',
    'eggplant': '茄子',
    'lettuce': '萵苣',
    'cabbage': '高麗菜',
    'bokchoy': '青江菜',
    'spinach': '菠菜',
    'kale': '羽衣甘藍',
    'radish': '白蘿蔔',
    'carrot': '紅蘿蔔',
    'onion': '洋蔥',
    'garlic': '大蒜',
    'potato': '馬鈴薯',
    'sweetpotato': '地瓜',
    'corn': '玉米',
    'rice': '水稻',
    'wheat': '小麥',
    'soybean': '黃豆',
    'citrus': '柑橘',
    'barley': '大麥',
    'sugarbeet': '甜菜',
    'grape': '葡萄',
    'peanut': '花生',
  };

  final Map<String, String> _soilTypeOptions = {
    'loamy': 'Loamy',
    'sandy': 'Sandy', 
    'clay': 'Clay',
    'silty': 'Silty',
  };

  final Map<String, String> _growthStageOptions = {
    'seedling': 'Seedling',
    'vegetative': 'Vegetative',
    'flowering': 'Flowering',
    'fruiting': 'Fruiting',
    'heading': 'Heading',
    'root_bulking': 'Root Bulking',
    'tuber_initiation': 'Tuber Initiation',
    'tuber_bulking': 'Tuber Bulking',
    'mature': 'Mature',
    'tasseling': 'Tasseling',
    'grain_fill': 'Grain Fill',
    'reproductive': 'Reproductive',
    'ripening': 'Ripening',
    'tillering': 'Tillering',
    'stem_elongation': 'Stem Elongation',
    'dormant': 'Dormant',
    'budbreak': 'Budbreak',
    'fruit_set': 'Fruit Set',
    'veraison': 'Veraison',
    'harvest': 'Harvest',
    'pegging': 'Pegging',
    'pod_fill': 'Pod Fill',
  };

  @override
  void dispose() {
    _soilMoistureC.dispose();
    _ecC.dispose();
    _airHumidityC.dispose();
    _rainfallC.dispose();
    _areaC.dispose();
    _temperatureC.dispose();
    super.dispose();
  }

  Future<void> _getIrrigationAdvice() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() {
      _isLoading = true;
      _apiResponse = null;
      _apiError = null;
    });

    try {
      final inputs = {
        'crop_id': _selectedCropId!,
        'soil_moisture': double.parse(_soilMoistureC.text),
        'ec': double.parse(_ecC.text),
        'soil_type': _selectedSoilType!,
        'air_humidity': double.parse(_airHumidityC.text),
        'rainfall': double.parse(_rainfallC.text),
        'area': double.parse(_areaC.text),
        'temperature': double.parse(_temperatureC.text),
        'growth_stage': _selectedGrowthStage!,
      };

      final data = await ApiService.getIrrigationAdvice(
        cropId: inputs['crop_id'] as String,
        soilMoisture: inputs['soil_moisture'] as double,
        ec: inputs['ec'] as double,
        soilType: inputs['soil_type'] as String,
        airHumidity: inputs['air_humidity'] as double,
        rainfall: inputs['rainfall'] as double,
        area: inputs['area'] as double,
        temperature: inputs['temperature'] as double,
        growthStage: inputs['growth_stage'] as String,
      );

      setState(() {
        _apiResponse = data;
      });
    } catch (e) {
      setState(() {
        _apiError = "建議獲取失敗: $e";
      });
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('智慧灌溉決策 💧'),
        backgroundColor: Colors.white,
        elevation: 1,
      ),
      body: SingleChildScrollView(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 1000),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _buildInputCard(),
                  const SizedBox(height: 32),
                  _buildResultArea(),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildInputCard() {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '輸入農場即時數據',
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: Colors.blue.shade800,
                    ),
              ),
              const SizedBox(height: 24),
              GridView.count(
                crossAxisCount: 3,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                childAspectRatio: 4,
                crossAxisSpacing: 16,
                mainAxisSpacing: 16,
                children: [
                  // 使用修正後的 _buildDropdown 方法
                  _buildDropdown(
                    options: _cropOptions,
                    label: '作物',
                    icon: Icons.grass_outlined,
                    onChanged: (val) => setState(() => _selectedCropId = val),
                  ),
                  _buildDropdown(
                    options: _soilTypeOptions,
                    label: '土壤類型',
                    icon: Icons.layers_outlined,
                    onChanged: (val) => setState(() => _selectedSoilType = val),
                  ),
                  _buildDropdown(
                    options: _growthStageOptions,
                    label: '生長階段',
                    icon: Icons.filter_vintage_outlined,
                    onChanged: (val) => setState(() => _selectedGrowthStage = val),
                  ),
                  
                  _buildTextField(_soilMoistureC, '土壤濕度 (%)', '例如: 22.5'),
                  _buildTextField(_ecC, 'EC 值 (mS/cm)', '例如: 1.9'),
                  _buildTextField(_airHumidityC, '空氣濕度 (%)', '例如: 65'),
                  _buildTextField(_rainfallC, '降雨量 (mm/24h)', '例如: 0'),
                  _buildTextField(_temperatureC, '當前溫度 (°C)', '例如: 25'),
                  _buildTextField(_areaC, '土地面積 (m²)', '例如: 100'),
                ],
              ),
              const SizedBox(height: 24),
              ElevatedButton.icon(
                icon: const Icon(Icons.analytics_outlined),
                label: const Text('獲取灌溉建議'),
                onPressed: _isLoading ? null : _getIrrigationAdvice,
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildResultArea() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_apiError != null) {
      return Center(
        child: Card(
          color: Colors.red[50],
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Text(_apiError!, style: const TextStyle(color: Colors.red)),
          ),
        ),
      );
    }

    if (_apiResponse == null) {
      return const Center(
        child: Text(
          '請輸入農場數據並點擊按鈕 💧',
          style: TextStyle(fontSize: 16, color: Colors.black54),
        ),
      );
    }

    final fused = _apiResponse!['fused_recommendation'];
    final expert = _apiResponse!['expert_system'];
    final llm = _apiResponse!['llm_system'];
    final schedule = _apiResponse!['schedule'] as List;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _buildFusedCard(fused),
        const SizedBox(height: 16),
        _buildScheduleCard(schedule),
        const SizedBox(height: 16),
        _buildDetailExpansion(expert, llm),
      ],
    );
  }

  Widget _buildFusedCard(Map<String, dynamic> fused) {
    return Card(
      elevation: 4,
      color: Colors.blue.shade50,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(color: Colors.blue.shade200),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '🧠 智慧灌溉決策 (融合版)',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: Colors.blue.shade900,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              fused['融合說明'] ?? fused['詳細建議'] ?? '請依照以下建議執行灌溉。',
              style: const TextStyle(fontSize: 16, height: 1.5),
            ),
            const SizedBox(height: 24),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatColumn('最終每日總水量',
                    fused['最終每日總水量(cc)'].toString(), 'cc / 天'),
                _buildStatColumn('最終每次水量',
                    fused['最終每次水量(cc)'].toString(), 'cc / m²'),
                _buildStatColumn('最終次數',
                    fused['最終次數'].toString(), '次 / 天'),
                _buildStatColumn('肥料指數 (EC)',
                    fused['肥料指數'].toString(), 'mS/cm'),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildScheduleCard(List<dynamic> schedule) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '📅 未來 7 天灌溉排程',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            ListView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: schedule.length,
              itemBuilder: (context, index) {
                final day = schedule[index];
                IconData icon;
                Color color;
                switch (day['action']) {
                  case '需要灌溉':
                    icon = Icons.water_drop;
                    color = Colors.blue.shade700;
                    break;
                  case '考慮灌溉':
                    icon = Icons.opacity;
                    color = Colors.blue.shade300;
                    break;
                  default:
                    icon = Icons.check_circle_outline;
                    color = Colors.green.shade600;
                }
                return ListTile(
                  leading: Icon(icon, color: color),
                  title: Text(
                    '第 ${day['day']} 天: ${day['action']} (建議水量 ${day['recommended_water']} cc)',
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                  subtitle: Text(
                    '原因: ${day['reason']} (預估濕度 ${day['predicted_moisture']}%)',
                  ),
                );
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDetailExpansion(Map<String, dynamic> expert, Map<String, dynamic> llm) {
    return ExpansionTile(
      title: const Text('顯示 AI 與專家系統的原始數據'),
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Card(
                elevation: 0,
                color: Colors.grey[100],
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('專家系統 (ML)', style: TextStyle(fontWeight: FontWeight.bold)),
                      const Divider(),
                      Text('適宜度: ${expert['環境適宜度']} (${expert['適宜度等級']})'),
                      Text('淨需求(mm): ${expert['淨灌溉需求(mm)']}'),
                      Text('蒸散量(mm): ${expert['蒸散量(mm/天)']}'),
                      Text('建議水量: ${expert['每次水量(cc)']} cc/m²'),
                      Text('建議次數: ${expert['建議灌溉次數']} 次'),
                      Text('詳細建議: ${expert['詳細建議']}', style: const TextStyle(fontSize: 12)),
                    ],
                  ),
                ),
              ),
            ),
            Expanded(
              child: Card(
                elevation: 0,
                color: Colors.grey[100],
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('AI 助理 (LLM)', style: TextStyle(fontWeight: FontWeight.bold)),
                      const Divider(),
                      Text('次數: ${llm['times_per_day']} 次'),
                      Text('早上: ${llm['morning_cc_per_m2']} cc/m²'),
                      Text('晚上: ${llm['evening_cc_per_m2']} cc/m²'),
                      Text('筆記: ${llm['notes']}', style: const TextStyle(fontSize: 12)),
                    ],
                  ),
                ),
              ),
            ),
          ],
        )
      ],
    );
  }

  Widget _buildStatColumn(String title, String value, String unit) {
    return Column(
      children: [
        Text(
          title,
          style: const TextStyle(fontSize: 14, color: Colors.black54),
        ),
        const SizedBox(height: 8),
        Text(
          value,
          style: TextStyle(
            fontSize: 28,
            fontWeight: FontWeight.bold,
            color: Colors.blue.shade700,
          ),
        ),
        Text(
          unit,
          style: const TextStyle(fontSize: 12, color: Colors.black54),
        ),
      ],
    );
  }

  Widget _buildTextField(
      TextEditingController controller, String label, String hint) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
      ),
      keyboardType: const TextInputType.numberWithOptions(decimal: true),
      inputFormatters: [
        FilteringTextInputFormatter.allow(RegExp(r'^\d*\.?\d*')),
      ],
      validator: (value) {
        if (value == null || value.isEmpty) {
          return '此欄位為必填';
        }
        return null;
      },
    );
  }

  // 修正後的 _buildDropdown 方法 - 只保留一個版本
  Widget _buildDropdown({
    required Map<String, String> options,
    required String label,
    required IconData icon,
    required void Function(String?) onChanged,
  }) {
    final items = options.entries.map((entry) {
      return DropdownMenuItem<String>(
        value: entry.key,
        child: Text(entry.value),
      );
    }).toList();

    return DropdownButtonFormField<String>(
      decoration: InputDecoration(
        labelText: label,
        prefixIcon: Icon(icon),
      ),
      items: items,
      onChanged: onChanged,
      validator: (value) => (value == null) ? '此欄位為必選' : null,
    );
  }
}