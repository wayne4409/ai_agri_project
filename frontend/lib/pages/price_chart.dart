import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

/**
 * 價格圖表 (簡易模擬版)
 * 這個 Widget 只接收日期和價格列表
 */
class PriceChart extends StatelessWidget {
  final List<String> dates;
  final List<double> prices;

  const PriceChart({
    super.key,
    required this.dates,
    required this.prices,
  });

  @override
  Widget build(BuildContext context) {
    final List<FlSpot> spots = [];
    for (int i = 0; i < dates.length; i++) {
      spots.add(FlSpot(i.toDouble(), prices[i]));
    }

    final minPrice = prices.reduce((a, b) => a < b ? a : b);
    final maxPrice = prices.reduce((a, b) => a > b ? a : b);
    final margin = (maxPrice - minPrice) * 0.2; // 20% 邊界

    return AspectRatio(
      aspectRatio: 1.7, // 圖表長寬比
      child: LineChart(
        LineChartData(
          // 觸控提示
          lineTouchData: LineTouchData(
            touchTooltipData: LineTouchTooltipData(
              // 新版 fl_chart 使用 getTooltipColor
              getTooltipColor: (FlSpot spot) => Colors.grey[800]!.withAlpha((255 * 0.8).toInt()),
              getTooltipItems: (touchedSpots) {
                return touchedSpots.map((spot) {
                  final index = spot.x.toInt();
                  if (index < 0 || index >= dates.length) return null;
                  return LineTooltipItem(
                    '${dates[index]}\n',
                    const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 14),
                    children: [
                      TextSpan(
                        text: '\$${prices[index].toStringAsFixed(1)}',
                        style: const TextStyle(color: Colors.cyan, fontSize: 12),
                      ),
                    ],
                  );
                }).toList();
              },
            ),
          ),
          
          // 格線
          gridData: FlGridData(
            show: true,
            drawVerticalLine: true,
            horizontalInterval: (maxPrice - minPrice) / 4,
            verticalInterval: 5,
            getDrawingHorizontalLine: (value) => FlLine(color: Colors.grey[300], strokeWidth: 0.5),
            getDrawingVerticalLine: (value) => FlLine(color: Colors.grey[300], strokeWidth: 0.5),
          ),
          
          // 邊框
          borderData: FlBorderData(
            show: true,
            border: Border.all(color: Colors.grey[400]!),
          ),

          // Y 軸 (價格)
          minY: (minPrice - margin).floorToDouble(),
          maxY: (maxPrice + margin).ceilToDouble(),
          titlesData: FlTitlesData(
            leftTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 40,
                getTitlesWidget: (value, meta) {
                  return Text(
                    value.toStringAsFixed(0),
                    style: const TextStyle(color: Colors.black54, fontSize: 12),
                    textAlign: TextAlign.right,
                  );
                },
              ),
            ),
            // 隱藏頂部、右側、底部的標籤
            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 30,
                interval: (dates.length / 5).floorToDouble(), // 顯示 5 個日期
                getTitlesWidget: (value, meta) {
                  final index = value.toInt();
                  if (index < 0 || index >= dates.length) return const Text('');
                  return Padding(
                    padding: const EdgeInsets.only(top: 8.0),
                    child: Text(
                      dates[index],
                      style: const TextStyle(color: Colors.black54, fontSize: 12),
                    ),
                  );
                },
              ),
            ),
          ),

          // 折線本身
          lineBarsData: [
            LineChartBarData(
              spots: spots,
              isCurved: true,
              color: Colors.cyan,
              barWidth: 4,
              isStrokeCapRound: true,
              dotData: const FlDotData(show: false),
              belowBarData: BarAreaData(
                show: true,
                color: Colors.cyan.withAlpha((255 * 0.2).toInt()),
              ),
            ),
          ],
        ),
      ),
    );
  }
}