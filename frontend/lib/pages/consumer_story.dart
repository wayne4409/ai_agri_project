import 'package:ai_agri_web/services/api_service.dart';
import 'package:flutter/material.dart';

// 這不再是 main.dart 的一部分，而是一個獨立的頁面
class ConsumerStory extends StatefulWidget {
  final String id;
  const ConsumerStory({super.key, required this.id});

  @override
  State<ConsumerStory> createState() => _ConsumerStoryState();
}

class _ConsumerStoryState extends State<ConsumerStory> {
  // 用 FutureBuilder 來處理 API 呼叫
  late final Future<Map<String, dynamic>> _storyFuture;

  @override
  void initState() {
    super.initState();
    // 在頁面初始化時，立即呼叫 API 抓取故事
    _storyFuture = ApiService.getStoryById(widget.id);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('產銷履歷故事 📖')),
      body: FutureBuilder<Map<String, dynamic>>(
        future: _storyFuture,
        builder: (context, snapshot) {
          // 1. 載入中
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }

          // 2. 發生錯誤
          if (snapshot.hasError) {
            return Center(
              child: Text(
                '載入故事失敗：${snapshot.error}',
                style: const TextStyle(color: Colors.red, fontSize: 18),
              ),
            );
          }

          // 3. 成功取得資料
          if (snapshot.hasData) {
            final story = snapshot.data!;
            // 從關聯資料中提取農民和作物名稱
            final farmerName = story['farmer']?['name'] ?? '匿名農民';
            final cropName = story['crop']?['name'] ?? '未指定作物';
            final imageUrl = story['imageUrl'];

            return Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 800),
                child: Card(
                  elevation: 4,
                  margin: const EdgeInsets.all(24),
                  child: Padding(
                    padding: const EdgeInsets.all(24.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          story['title'] ?? '故事標題',
                          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                                fontWeight: FontWeight.bold,
                                color: Colors.green.shade800,
                              ),
                        ),
                        const SizedBox(height: 16),
                        Text(
                          '由 $farmerName 為您帶來 $cropName 的故事',
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                color: Colors.black54,
                                fontStyle: FontStyle.italic,
                              ),
                        ),
                        const Divider(height: 32),
                        if (imageUrl != null && imageUrl.isNotEmpty)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 16.0),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(12),
                              child: Image.network(
                                imageUrl,
                                fit: BoxFit.cover,
                                width: double.infinity,
                                height: 300,
                                // 處理圖片載入失敗
                                errorBuilder: (context, error, stackTrace) {
                                  return Container(
                                    height: 300,
                                    color: Colors.grey[200],
                                    child: const Center(child: Icon(Icons.broken_image, color: Colors.grey, size: 48)),
                                  );
                                },
                              ),
                            ),
                          ),
                        Text(
                          story['content'] ?? '沒有內容',
                          style: const TextStyle(fontSize: 18, height: 1.6),
                        ),
                        const SizedBox(height: 24),
                         Text(
                          '發表於：${story['createdAt'] ?? ''}', // createdAt 應該會是 ISO 格式字串
                          style: const TextStyle(fontSize: 14, color: Colors.grey),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            );
          }

          // 4. 預設狀態 (不應該發生)
          return const Center(child: Text('正在載入故事...'));
        },
      ),
    );
  }
}

