import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

// ✅ 修正後的相對路徑匯入
import 'pages/main_shell.dart';
import 'pages/recommend_page.dart';
import 'pages/price_page.dart';
import 'pages/consumer_story.dart';
import 'pages/farmer_admin_page.dart';
import 'pages/irrigation_page.dart'; // ✅ [新增] 導入灌溉頁面


final _rootNavigatorKey = GlobalKey<NavigatorState>();

void main() => runApp(const App());

class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) {
    final router = GoRouter(
      navigatorKey: _rootNavigatorKey,
      initialLocation: '/recommend',
      routes: [
        // ✅ 獨立的故事頁面路由
        GoRoute(
          path: '/story/:id',
          builder: (ctx, st) =>
              ConsumerStory(id: st.pathParameters['id'] ?? 'error-no-id'),
        ),

        // 分頁導覽外殼
        StatefulShellRoute.indexedStack(
          builder: (context, state, navigationShell) {
            return MainShell(navigationShell: navigationShell);
          },
          branches: [
            // 分支 0: 作物推薦
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: '/recommend',
                  builder: (context, state) => const RecommendPage(),
                ),
              ],
            ),
            // 分支 1: 價格預測
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: '/price',
                  builder: (context, state) => const PricePage(),
                ),
              ],
            ),
            // ✅ [新增] 分支 2: 灌溉決策
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: '/irrigation', // ✅ 新路徑
                  builder: (context, state) => const IrrigationPage(), // ✅ 新頁面
                ),
              ],
            ),
            // ✅ [修改] 分支 3: 農民管理
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: '/admin',
                  builder: (context, state) => const FarmerAdminPage(),
                ),
              ],
            ),
          ],
        ),
      ],
    );

    return MaterialApp.router(
      title: 'AI 農業整合平台',
      routerConfig: router,
      theme: ThemeData(
        primarySwatch: Colors.green,
        scaffoldBackgroundColor: const Color(0xFFF8FAF6),
        cardTheme: const CardThemeData(
          color: Colors.white,
          elevation: 2,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.all(Radius.circular(16)),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(12.0),
          ),
          filled: true,
          fillColor: Colors.white,
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: Colors.green.shade600,
            foregroundColor: Colors.white,
            textStyle: const TextStyle(fontSize: 18),
            padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12.0),
            ),
          ),
        ),
      ),
    );
  }
}