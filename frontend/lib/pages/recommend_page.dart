import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class RecommendPage extends StatefulWidget {
  const RecommendPage({super.key});

  @override
  State<RecommendPage> createState() => _RecommendPageState();
}

class _RecommendPageState extends State<RecommendPage> {
  // 移除 FormKey，因為我們允許部分提交
  // final _formKey = GlobalKey<FormState>(); 
  
  // 為每個輸入框建立控制器
  final _soilMoistureC = TextEditingController();
  final _ecC = TextEditingController();
  final _airHumidityC = TextEditingController();
  final _rainfallC = TextEditingController();

  bool _isLoading = false;
  String? _errorMessage;
  
  // ✅ V3：用兩個獨立的列表來儲存結果
  List<dynamic> _expertResults = [];
  List<dynamic> _llmResults = [];

  Future<void> _getRecommendations() async {
    // ✅ V3：不再需要表單驗證
    // if (!_formKey.currentState!.validate()) {
    //   return;
    // }

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _expertResults = [];
      _llmResults = [];
    });

    try {
      // ✅ V3：使用 tryParse，如果輸入為空或無效，則傳遞 null
      final data = await ApiService.getCropRecommendations(
        soil_moisture: double.tryParse(_soilMoistureC.text),
        ec: double.tryParse(_ecC.text),
        air_humidity: double.tryParse(_airHumidityC.text),
        rainfall: double.tryParse(_rainfallC.text),
      );

      if (mounted) {
        setState(() {
          // ✅ V3：分別解析兩個結果列表
          _expertResults = data['expert_system'] ?? [];
          _llmResults = data['llm_suggestion'] ?? [];
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _errorMessage = e.toString();
        });
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  void dispose() {
    _soilMoistureC.dispose();
    _ecC.dispose();
    _airHumidityC.dispose();
    _rainfallC.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;

    return Scaffold(
      appBar: AppBar(
        title: const Text('作物推薦系統 (V3 混合模式) 🤖'),
        backgroundColor: Colors.white,
        elevation: 1,
      ),
      body: SingleChildScrollView(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 1000), // 加寬
              child: Column(
                children: [
                  // --- 輸入卡片 ---
                  Card(
                    elevation: 2,
                    child: Padding(
                      padding: const EdgeInsets.all(20.0),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(
                            '輸入環境數據 (可選填)',
                            style: textTheme.headlineSmall?.copyWith(
                              fontWeight: FontWeight.bold,
                              color: Colors.green.shade800,
                            ),
                          ),
                          const SizedBox(height: 24),
                          // ✅ V3：使用 Grid 佈局
                          GridView.count(
                            crossAxisCount: 2, // 2x2 網格
                            shrinkWrap: true,
                            physics: const NeverScrollableScrollPhysics(),
                            childAspectRatio: 4, // 調整輸入框高度
                            crossAxisSpacing: 16,
                            mainAxisSpacing: 16,
                            children: [
                              _buildTextField(
                                controller: _soilMoistureC,
                                label: '土壤濕度 (%)',
                                hint: '例如: 25',
                                icon: Icons.water_drop_outlined,
                              ),
                              _buildTextField(
                                controller: _ecC,
                                label: '電導度 EC (mS/cm)',
                                hint: '例如: 1.5',
                                icon: Icons.bolt_outlined,
                              ),
                              _buildTextField(
                                controller: _airHumidityC,
                                label: '空氣濕度 (%)',
                                hint: '例如: 60',
                                icon: Icons.air_outlined,
                              ),
                              _buildTextField(
                                controller: _rainfallC,
                                label: '降雨量 (mm/週)',
                                hint: '例如: 30',
                                icon: Icons.cloudy_snowing,
                              ),
                            ],
                          ),
                          const SizedBox(height: 24),
                          ElevatedButton.icon(
                            icon: const Icon(Icons.analytics_outlined),
                            label: const Text('獲取推薦'),
                            onPressed: _isLoading ? null : _getRecommendations,
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 32),
                  
                  // --- 結果區域 ---
                  _buildResultsArea(),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  // 輔助函式：建立輸入框
  Widget _buildTextField({
    required TextEditingController controller,
    required String label,
    required String hint,
    required IconData icon,
  }) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
        prefixIcon: Icon(icon),
      ),
      keyboardType: const TextInputType.numberWithOptions(decimal: true),
      inputFormatters: [
        FilteringTextInputFormatter.allow(RegExp(r'^\d*\.?\d*')),
      ],
      // ✅ V3：移除 validator
    );
  }

  // 輔助函式：建立結果顯示區域
  Widget _buildResultsArea() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_errorMessage != null) {
      return Card(
        color: Colors.red[50],
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Text(
            '發生錯誤：\n$_errorMessage',
            style: const TextStyle(color: Colors.red),
          ),
        ),
      );
    }

    if (_expertResults.isEmpty && _llmResults.isEmpty) {
      return const Center(
        child: Text(
          '請輸入環境數據並點擊「獲取推薦」 🌾',
          style: TextStyle(fontSize: 16, color: Colors.black54),
        ),
      );
    }

    // ✅ V3：顯示兩個列表
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // --- 1. 演算法推薦 ---
        if (_expertResults.isNotEmpty) ...[
          Text(
            '演算法推薦 (Top 3)',
            style: Theme.of(context).textTheme.headlineSmall,
          ),
          const SizedBox(height: 12),
          ListView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            itemCount: _expertResults.length,
            itemBuilder: (context, index) {
              final item = _expertResults[index] as Map<String, dynamic>;
              return _buildExpertCard(item, index + 1);
            },
          ),
        ],

        // --- 2. AI 助理建議 ---
        if (_llmResults.isNotEmpty) ...[
          const SizedBox(height: 32),
          Text(
            'AI 助理建議',
            style: Theme.of(context).textTheme.headlineSmall,
          ),
          const SizedBox(height: 12),
          ListView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            itemCount: _llmResults.length,
            itemBuilder: (context, index) {
              final item = _llmResults[index] as Map<String, dynamic>;
              return _buildLlmCard(item);
            },
          ),
        ],
      ],
    );
  }

  // 輔助函式：演算法推薦卡片 (V2 風格)
  Widget _buildExpertCard(Map<String, dynamic> item, int rank) {
    final double score = (item['score'] as num?)?.toDouble() ?? 0.0;
    final double confidence = (item['confidence'] as num?)?.toDouble() ?? 0.0;
    final String explanation = item['explanation'] ?? '無';

    return Card(
      elevation: 2,
      margin: const EdgeInsets.symmetric(vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '$rank. ${item['name'] ?? '未知作物'}',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: Colors.green.shade700,
                  ),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                _buildStatChip('總分', score.toStringAsFixed(2), Colors.blue),
                const SizedBox(width: 8),
                _buildStatChip('信心度', '${(confidence * 100).toStringAsFixed(0)}%', Colors.orange),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              '簡評：$explanation',
              style: const TextStyle(fontSize: 15, color: Colors.black87),
            ),
          ],
        ),
      ),
    );
  }

  // 輔助函式：LLM 建議卡片 (新)
  Widget _buildLlmCard(Map<String, dynamic> item) {
    return Card(
      elevation: 2,
      margin: const EdgeInsets.symmetric(vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.psychology_outlined, color: Colors.purple.shade300, size: 32),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    item['name'] ?? 'AI 建議',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.bold,
                          color: Colors.purple.shade700,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    item['reason'] ?? '...',
                    style: const TextStyle(fontSize: 15, color: Colors.black87, height: 1.5),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  // 輔助函式：建立狀態標籤
  Widget _buildStatChip(String label, String value, MaterialColor color) {
  return Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
    decoration: BoxDecoration(
      // 修正 2：將 withOpacity(0.1) 改為 withAlpha(26)
      color: color.withAlpha(26), 
      borderRadius: BorderRadius.circular(20),
      // 修正 3：將 withOpacity(0.5) 改為 withAlpha(128)
      border: Border.all(color: color.withAlpha(128)),
    ),
    child: Text(
      '$label: $value',
      style: TextStyle(
        // 修正 1：'color' 變數來自 MaterialColor，它保證有 .shade800
        color: color.shade800, 
        fontWeight: FontWeight.bold,
        fontSize: 12,
      ),
    ),
  );
}
}