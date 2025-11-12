import { IsNumber, IsOptional } from 'class-validator';

/**
 * V3 作物推薦 (混合系統) 的資料傳輸物件 (DTO)
 * 所有欄位都是可選的
 */
export class RecommendCropDto {
  @IsNumber()
  @IsOptional() // ✅ 允許為空 (null or undefined)
  soil_moisture?: number;

  @IsNumber()
  @IsOptional() // ✅ 允許為空
  ec?: number;

  @IsNumber()
  @IsOptional() // ✅ 允許為空
  air_humidity?: number;

  @IsNumber()
  @IsOptional() // ✅ 允許為空
  rainfall?: number;
}