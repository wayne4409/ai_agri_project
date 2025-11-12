import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';

class FarmerAdminPage extends StatefulWidget {
  const FarmerAdminPage({super.key});

  @override
  State<FarmerAdminPage> createState() => _FarmerAdminPageState();
}

class _FarmerAdminPageState extends State<FarmerAdminPage> {
  final _formKey = GlobalKey<FormState>();
  final _titleC = TextEditingController();
  final _contentC = TextEditingController();
  final _imageUrlC = TextEditingController();

  bool _isLoading = false;
  String? _successMessage;

  // --- 關鍵步驟 ---
  //
  // 為了簡化測試，我們假設您已經知道要為哪個農民和作物發表故事
  // 請在測試前，手動去您的 MySQL 資料庫新增一筆 farmer 和一筆 crop
  // 然後將它們的 UUID 填入下方
  //
  // TODO: 請將這裡替換為您資料庫中的真實 ID
  final String _hardcodedFarmerId = '請填入您資料庫中的 Farmer ID';
  final String _hardcodedCropId = '請填入您資料庫中的 Crop ID';
  //
  // --- 關鍵步驟結束 ---

  Future<void> _submitStory() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }
    
    // 檢查 ID 是否已填寫
    if (_hardcodedFarmerId.startsWith('請填入') || _hardcodedCropId.startsWith('請填入')) {
       ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('錯誤：請先在 farmer_admin_page.dart 中填入測試用的 Farmer ID 和 Crop ID'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }

    setState(() {
      _isLoading = true;
      _successMessage = null;
    });

    try {
      final newStory = await ApiService.createStory(
        title: _titleC.text,
        content: _contentC.text,
        imageUrl: _imageUrlC.text.isNotEmpty ? _imageUrlC.text : null,
        farmerId: _hardcodedFarmerId,
        cropId: _hardcodedCropId,
      );

      // 清空表單
      _titleC.clear();
      _contentC.clear();
      _imageUrlC.clear();

      // 顯示成功訊息
      setState(() {
        _successMessage = '故事發表成功！\n新故事 ID: ${newStory['id']}';
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('故事發表成功！ID: ${newStory['id']}'),
          backgroundColor: Colors.green,
        ),
      );

    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('發表失敗：$e'),
          backgroundColor: Colors.red,
        ),
      );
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
        title: const Text('農民管理 🚜'),
        backgroundColor: Colors.white,
        elevation: 1,
      ),
      body: SingleChildScrollView(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 800), // 限制最大寬度
              child: Card(
                elevation: 2,
                child: Padding(
                  padding: const EdgeInsets.all(24.0),
                  child: Form(
                    key: _formKey,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          '發表新故事',
                          style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                                fontWeight: FontWeight.bold,
                                color: Colors.green.shade800,
                              ),
                        ),
                        const SizedBox(height: 24),
                        TextFormField(
                          controller: _titleC,
                          decoration: const InputDecoration(
                            labelText: '故事標題',
                            hintText: '例如：第一週：下種與施肥',
                            prefixIcon: Icon(Icons.title),
                          ),
                          validator: (value) => (value?.isEmpty ?? true) ? '標題不能為空' : null,
                        ),
                        const SizedBox(height: 16),
                        TextFormField(
                          controller: _contentC,
                          decoration: const InputDecoration(
                            labelText: '故事內容',
                            hintText: '今天的天氣很好，我們開始為這批作物...',
                            prefixIcon: Icon(Icons.article_outlined),
                          ),
                          maxLines: 5,
                          validator: (value) => (value?.isEmpty ?? true) ? '內容不能為空' : null,
                        ),
                         const SizedBox(height: 16),
                        TextFormField(
                          controller: _imageUrlC,
                          decoration: const InputDecoration(
                            labelText: '照片網址 (選填)',
                            hintText: 'https://example.com/image.png',
                            prefixIcon: Icon(Icons.image_outlined),
                          ),
                          keyboardType: TextInputType.url,
                        ),
                        const SizedBox(height: 24),
                        ElevatedButton.icon(
                          icon: const Icon(Icons.send_outlined),
                          label: const Text('發表故事'),
                          onPressed: _isLoading ? null : _submitStory,
                        ),
                        if (_isLoading)
                          const Padding(
                            padding: EdgeInsets.only(top: 16.0),
                            child: Center(child: CircularProgressIndicator()),
                          ),
                        if (_successMessage != null)
                           Padding(
                            padding: const EdgeInsets.only(top: 16.0),
                            child: Text(
                              _successMessage!,
                              style: const TextStyle(color: Colors.green, fontSize: 16),
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

