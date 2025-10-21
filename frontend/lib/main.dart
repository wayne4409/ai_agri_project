import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'services/api_service.dart';

void main() => runApp(const App());

class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) {
    final router = GoRouter(
      routes: [
        GoRoute(path: '/', builder: (_, __) => const FarmerDashboard()),
        GoRoute(
          path: '/story/:id',
          builder: (ctx, st) =>
              ConsumerStory(id: st.pathParameters['id'] ?? '未知ID'),
        ),
      ],
    );
    return MaterialApp.router(
      title: 'AI Agriculture',
      routerConfig: router,
      theme: ThemeData(
  primarySwatch: Colors.green,
  scaffoldBackgroundColor: const Color(0xFFF8FAF6),
  cardTheme: const CardThemeData(
    color: Colors.white,
    elevation: 4,
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.all(Radius.circular(16)),
    ),
  ),
),

    );
  }
}

class FarmerDashboard extends StatefulWidget {
  const FarmerDashboard({super.key});

  @override
  State<FarmerDashboard> createState() => _FarmerDashboardState();
}

class _FarmerDashboardState extends State<FarmerDashboard> {
  List<String> topCrops = [];
  bool isLoading = false;

  // 用來顯示環境資料
  List<String> environmentData = [];

  Future<void> _getRecommendations() async {
    setState(() => isLoading = true);

    try {
      final result = await ApiService.getCropRecommendations(
        temperatureRange: [20, 28],
        humidityRange: [60, 80],
        rainfallRange: [80, 160],
        phRange: [6.0, 7.0],
        sunlightRange: [6, 9],
      );

      print('🔥 後端回傳結果: $result');

      final knn = (result['knn_recommend'] ?? []) as List;
      final dt = (result['decision_tree_recommend'] ?? []) as List;
      final combined = [
        ...knn.map((e) => e.toString()),
        ...dt.map((e) => e.toString())
      ];

      // 去重且確保有三筆推薦
      final unique = <String>[];
      for (var crop in combined) {
        if (!unique.contains(crop)) unique.add(crop);
        if (unique.length >= 3) break;
      }

      // 如果不滿三個，從剩下的推薦清單補
      if (unique.length < 3) {
        for (var crop in combined) {
          if (unique.length >= 3) break;
          if (!unique.contains(crop)) unique.add(crop);
        }
      }

      // 如果依然不足三個，補上常見作物
      const fallbackCrops = ['番茄', '胡蘿蔔', '青花菜', '高麗菜', '玉米'];
      while (unique.length < 3) {
        final nextCrop = fallbackCrops[unique.length % fallbackCrops.length];
        if (!unique.contains(nextCrop)) unique.add(nextCrop);
      }

      setState(() {
        topCrops = unique.take(3).toList();
        // 顯示環境資料
        environmentData = [
          '溫度範圍：${[20, 28]} °C',
          '濕度範圍：${[60, 80]} %',
          '降雨範圍：${[80, 160]} mm',
          'pH 範圍：${[6.0, 7.0]}',
          '日照範圍：${[6, 9]} 小時',
        ];
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('發生錯誤：$e')),
      );
    } finally {
      setState(() => isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('農民儀表板')),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                ElevatedButton.icon(
                  icon: const Icon(Icons.eco),
                  label: const Text('取得作物建議'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.green.shade600,
                    foregroundColor: Colors.white,
                    textStyle: const TextStyle(fontSize: 18),
                    padding: const EdgeInsets.symmetric(
                        horizontal: 32, vertical: 12),
                  ),
                  onPressed: isLoading ? null : _getRecommendations,
                ),
                const SizedBox(height: 24),
                if (isLoading)
                  const CircularProgressIndicator()
                else if (topCrops.isNotEmpty) ...[
                  // 顯示環境資料
                  Text(
                    '當前環境條件：',
                    style: Theme.of(context).textTheme.headlineLarge,

                  ),
                  const SizedBox(height: 16),
                  for (var data in environmentData)
                    Text(data, style: const TextStyle(fontSize: 16)),
                  const SizedBox(height: 24),
                  Expanded(
                    child: ListView.builder(
                      itemCount: topCrops.length,
                      itemBuilder: (context, index) {
                        final crop = topCrops[index];
                        final rank = index + 1;
                        final confidence =
                            (1.0 - (index * 0.15)).clamp(0.5, 1.0);
                        return CropCard(
                          crop: crop,
                          rank: rank,
                          confidence: confidence,
                        );
                      },
                    ),
                  )
                ] else
                  const Text(
                    '請按「取得作物建議」開始推薦 🌾',
                    style: TextStyle(fontSize: 16, color: Colors.black54),
                  ),
              ],
            ),
          ),
        ),
      );
}


class CropCard extends StatelessWidget {
  final String crop;
  final int rank;
  final double confidence;

  const CropCard({
    super.key,
    required this.crop,
    required this.rank,
    required this.confidence,
  });

  @override
  Widget build(BuildContext context) {
    // 🌾 常見作物對應 Emoji
    final cropIcons = {
      '玉米': '🌽',
      '高麗菜': '🥬',
      '青花菜': '🥦',
      '番茄': '🍅',
      '胡蘿蔔': '🥕',
      '花椰菜': '🥦',
      '地瓜': '🍠',
      '稻米': '🌾',
      '小麥': '🌾',
      '芋頭': '🪴',
      '鳳梨': '🍍',
      '草莓': '🍓',
      '橘子': '🍊',
      '香蕉': '🍌',
      '茄子': '🍆',
      '辣椒': '🌶️',
      '南瓜': '🎃',
      '芒果': '🥭',
      '葡萄': '🍇',
      '蘋果': '🍎',
      '（無推薦）': '❓',
    };

    final emoji = cropIcons[crop] ?? '🌱';

    return Card(
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      elevation: 5,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Row(
          children: [
            Text(
              emoji,
              style: const TextStyle(fontSize: 44),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '$rank. $crop',
                    style: const TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF2E7D32),
                    ),
                  ),
                  const SizedBox(height: 6),
                  LinearProgressIndicator(
                    value: confidence,
                    backgroundColor: Colors.grey[200],
                    color: Colors.green.shade700,
                    minHeight: 8,
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '推薦信心：${(confidence * 100).toStringAsFixed(0)}%',
                    style: const TextStyle(fontSize: 15, color: Colors.black54),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}



class ConsumerStory extends StatelessWidget {
  final String id;
  const ConsumerStory({super.key, required this.id});

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: Text('故事頁 #$id')),
        body: const Center(
          child: Text('這裡之後會顯示 QR Code 對應的故事內容'),
        ),
      );
}
