// frontend/lib/pages/price_chart.dart (V9 - 修正 fl_chart 0.69.0 語法)

import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

/// [資料模型] 儲存 API 回傳的每一筆預測
class PriceForecastItem {
  final DateTime date;
  final double predictedPrice;
  final double predictedVolume;

  PriceForecastItem({
    required this.date,
    required this.predictedPrice,
    required this.predictedVolume,
  });

  /// 從 API 的 JSON 格式解析資料
  factory PriceForecastItem.fromJson(Map<String, dynamic> json) {
    return PriceForecastItem(
      date: DateTime.parse(json['date'] as String),
      predictedPrice: (json['predicted_price'] as num).toDouble(),
      predictedVolume: (json['predicted_volume'] as num).toDouble(),
    );
  }
}

/// 價格圖表 (V9 - 雙 Y 軸真實 API 版 - 修正 fl_chart 0.69.0 語法)
class PriceChart extends StatelessWidget {
  final List<PriceForecastItem> forecast;

  const PriceChart({
    super.key,
    required this.forecast,
  });

  @override
  Widget build(BuildContext context) {
    final List<FlSpot> priceSpots = [];
    final List<FlSpot> volumeSpots = [];

    if (forecast.isEmpty) {
      return const AspectRatio(
        aspectRatio: 1.7,
        child: Center(child: Text('無預測資料可顯示')),
      );
    }

    for (int i = 0; i < forecast.length; i++) {
      priceSpots.add(FlSpot(i.toDouble(), forecast[i].predictedPrice));
      volumeSpots.add(FlSpot(i.toDouble(), forecast[i].predictedVolume));
    }

    // 分別計算兩組資料的邊界
    final minPrice = priceSpots.map((e) => e.y).reduce((a, b) => a < b ? a : b);
    final maxPrice = priceSpots.map((e) => e.y).reduce((a, b) => a > b ? a : b);
    final minVolume = volumeSpots.map((e) => e.y).reduce((a, b) => a < b ? a : b);
    final maxVolume = volumeSpots.map((e) => e.y).reduce((a, b) => a > b ? a : b);

    final priceMargin = (maxPrice - minPrice).clamp(1.0, 100.0) * 0.2;
    final volumeMargin = (maxVolume - minVolume).clamp(100.0, 100000.0) * 0.2;

    return AspectRatio(
      aspectRatio: 1.7,
      child: LineChart(
        LineChartData(
          // 圖表範圍設定
          minX: 0,
          maxX: (forecast.length - 1).toDouble(),
          minY: (minPrice - priceMargin).floorToDouble(),
          maxY: (maxPrice + priceMargin).ceilToDouble(),

          // 觸控提示 (顯示價格與交易量)
          lineTouchData: LineTouchData(
            getTouchedSpotIndicator: (barData, spotIndexes) {
              return spotIndexes.map((spotIndex) {
                return TouchedSpotIndicatorData(
                  FlLine(color: Colors.grey, strokeWidth: 0.5),
                  FlDotData(
                    getDotPainter: (spot, percent, barData, index) {
                      return FlDotCirclePainter(
                        radius: 4,
                        color: barData.color ?? Colors.cyan,
                        strokeWidth: 2,
                        strokeColor: Colors.white,
                      );
                    },
                  ),
                );
              }).toList();
            },
            touchTooltipData: LineTouchTooltipData(
              getTooltipColor: (FlSpot spot) =>
                  Colors.grey[800]!.withAlpha((255 * 0.9).toInt()),
              getTooltipItems: (touchedSpots) {
                if (touchedSpots.isEmpty) {
                  return [];
                }
                
                final index = touchedSpots[0].x.toInt();
                
                if (index < 0 || index >= forecast.length) {
                  return [];
                }

                final item = forecast[index];
                final dateStr = DateFormat('MM/dd').format(item.date);

                return [
                  LineTooltipItem(
                    '$dateStr\n',
                    const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.bold,
                        fontSize: 14),
                    children: [
                      TextSpan(
                        text:
                            '價格: \$${item.predictedPrice.toStringAsFixed(1)}\n',
                        style: const TextStyle(
                            color: Colors.cyan, fontSize: 12),
                      ),
                      TextSpan(
                        text:
                            '交易量: ${item.predictedVolume.toStringAsFixed(0)} kg',
                        style: const TextStyle(
                            color: Colors.orange, fontSize: 12),
                      ),
                    ],
                  )
                ];
              },
            ),
          ),

          // 格線
          gridData: FlGridData(
            show: true,
            drawVerticalLine: true,
            horizontalInterval:
                ((maxPrice - minPrice) / 4).clamp(1, double.maxFinite),
            verticalInterval: 1,
            getDrawingHorizontalLine: (value) =>
                FlLine(color: Colors.grey[300], strokeWidth: 0.5),
            getDrawingVerticalLine: (value) =>
                FlLine(color: Colors.grey[300], strokeWidth: 0.5),
          ),

          // 邊框
          borderData: FlBorderData(
            show: true,
            border: Border.all(color: Colors.grey[400]!),
          ),

          // 標題資料
          titlesData: FlTitlesData(
            // Y-Axis 1 (Left) - Price
            leftTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 40,
                getTitlesWidget: (value, meta) {
                  return Padding(
                    padding: const EdgeInsets.only(right: 4.0),
                    child: Text(
                      value.toStringAsFixed(0),
                      style: const TextStyle(color: Colors.cyan, fontSize: 12),
                      textAlign: TextAlign.right,
                    ),
                  );
                },
              ),
            ),

            // Y-Axis 2 (Right) - Volume (在 fl_chart 0.69.0 中，右側Y軸用於第二個數據集)
            rightTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 40,
                getTitlesWidget: (value, meta) {
                  // 將交易量值映射到價格範圍內進行顯示
                  double volumeValue = _mapVolumeToPriceRange(
                    value, 
                    minVolume, 
                    maxVolume, 
                    minPrice, 
                    maxPrice
                  );
                  
                  String text;
                  if (volumeValue > 1000) {
                    text = '${(volumeValue / 1000).toStringAsFixed(0)}k';
                  } else {
                    text = volumeValue.toStringAsFixed(0);
                  }
                  return Padding(
                    padding: const EdgeInsets.only(left: 4.0),
                    child: Text(
                      text,
                      style: const TextStyle(color: Colors.orange, fontSize: 12),
                      textAlign: TextAlign.left,
                    ),
                  );
                },
              ),
            ),

            // X-Axis (Bottom) - Date
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 30,
                interval: 1,
                getTitlesWidget: (value, meta) {
                  final index = value.toInt();
                  if (index < 0 || index >= forecast.length) return const Text('');
                  final date = forecast[index].date;
                  return Padding(
                    padding: const EdgeInsets.only(top: 8.0),
                    child: Text(
                      DateFormat('MM/dd').format(date),
                      style: const TextStyle(color: Colors.black54, fontSize: 12),
                    ),
                  );
                },
              ),
            ),
            
            topTitles: const AxisTitles(
              sideTitles: SideTitles(showTitles: false),
            ),
          ),

          // 折線 (兩條線 - 在 fl_chart 0.69.0 中使用單一Y軸範圍)
          lineBarsData: [
            // Line 1: Price (主要Y軸)
            LineChartBarData(
              spots: priceSpots,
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
            // Line 2: Volume (使用相同的Y軸範圍，但通過右側標題顯示實際值)
            LineChartBarData(
              spots: _mapVolumeSpotsToPriceRange(
                volumeSpots, minVolume, maxVolume, minPrice, maxPrice
              ),
              isCurved: true,
              color: Colors.orange,
              barWidth: 2,
              isStrokeCapRound: true,
              dotData: const FlDotData(show: false),
              belowBarData: BarAreaData(
                show: true,
                color: Colors.orange.withAlpha((255 * 0.1).toInt()),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // 將交易量點映射到價格範圍內
  List<FlSpot> _mapVolumeSpotsToPriceRange(
    List<FlSpot> volumeSpots, 
    double minVolume, 
    double maxVolume, 
    double minPrice, 
    double maxPrice
  ) {
    return volumeSpots.map((spot) {
      double normalizedVolume = (spot.y - minVolume) / (maxVolume - minVolume);
      double mappedY = minPrice + normalizedVolume * (maxPrice - minPrice);
      return FlSpot(spot.x, mappedY);
    }).toList();
  }

  // 將交易量值映射回原始範圍用於顯示
  double _mapVolumeToPriceRange(
    double displayedValue, 
    double minVolume, 
    double maxVolume, 
    double minPrice, 
    double maxPrice
  ) {
    double normalizedValue = (displayedValue - minPrice) / (maxPrice - minPrice);
    return minVolume + normalizedValue * (maxVolume - minVolume);
  }
}