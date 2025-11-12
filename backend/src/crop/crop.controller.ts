import { Controller, Post, Body, HttpCode, HttpStatus, ValidationPipe } from '@nestjs/common';
import { CropService } from './crop.service';
import { RecommendCropDto } from './dto/recommend-crop.dto';
// predict-price.dto 已不再需要

@Controller('api/crop')
export class CropController {
  constructor(private readonly cropService: CropService) {}

  /**
   * V2 作物推薦 (專家系統)
   */
  @Post('recommend')
  @HttpCode(HttpStatus.OK)
  recommend(@Body(new ValidationPipe()) body: RecommendCropDto) {
    return this.cropService.recommend(body);
  }

  // --- V3 價格預測相關 API (已移除) ---
}