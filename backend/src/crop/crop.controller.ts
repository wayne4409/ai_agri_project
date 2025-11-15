// backend/src/crop/crop.controller.ts (已更新)

import {
  Controller,
  Post,
  Body,
  HttpCode,
  HttpStatus,
  ValidationPipe,
  Get,
  Query,
} from '@nestjs/common';
import { CropService } from './crop.service';
import { RecommendCropDto } from './dto/recommend-crop.dto';
import { IrrigationAdviceDto } from './dto/irrigation-advice.dto'; // ✅ [新增] 導入 DTO

@Controller('api/crop')
export class CropController {
  constructor(private readonly cropService: CropService) {}

  /**
   * V3 作物推薦 (混合系統)
   */
  @Post('recommend')
  @HttpCode(HttpStatus.OK)
  recommend(@Body(new ValidationPipe()) body: RecommendCropDto) {
    return this.cropService.recommend(body);
  }

  /**
   * V3 獲取價格預測
   */
  @Get('prices')
  @HttpCode(HttpStatus.OK)
  getPricePrediction(@Query('crop') cropName?: string) {
    return this.cropService.getPricePrediction(cropName);
  }

  // --- ✅ V3 灌溉決策 API (已新增) ---
  @Post('irrigation')
  @HttpCode(HttpStatus.OK)
  getIrrigationAdvice(
    @Body(new ValidationPipe()) body: IrrigationAdviceDto,
  ) {
    // 呼叫 service 中的新函式
    return this.cropService.getIrrigationAdvice(body);
  }
  @Post('llm-only-advice')
  @HttpCode(200)
  async getLlmOnlyAdvice(@Body() dto: IrrigationAdviceDto) {
    // 這裡的 dto.crop_id 內容會是 "超級茄子"
    try {
      return await this.cropService.getLlmOnlyAdvice(dto);
    } catch (error) {
      // 服務層拋出的錯誤會在這裡被捕獲
      throw error;
    }
  }
}