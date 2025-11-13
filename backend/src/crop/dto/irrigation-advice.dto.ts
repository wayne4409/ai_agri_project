// backend/src/crop/dto/irrigation-advice.dto.ts

import { IsString, IsNotEmpty, IsNumber, IsIn } from 'class-validator';

// 根據您的 irrigation_logic.py 檔案，定義有效的土壤類型
const SOIL_TYPES = ['sandy', 'clay', 'loamy', 'silty'];

export class IrrigationAdviceDto {
  @IsString()
  @IsNotEmpty()
  crop_id: string;

  @IsNumber()
  @IsNotEmpty()
  soil_moisture: number;

  @IsNumber()
  @IsNotEmpty()
  ec: number;

  @IsString()
  @IsIn(SOIL_TYPES, { message: '土壤類型必須是 sandy, clay, loamy 或 silty 之一' })
  @IsNotEmpty()
  soil_type: string;

  @IsNumber()
  @IsNotEmpty()
  air_humidity: number;

  @IsNumber()
  @IsNotEmpty()
  rainfall: number;

  @IsNumber()
  @IsNotEmpty()
  area: number;

  @IsNumber()
  @IsNotEmpty()
  temperature: number;

  @IsString()
  @IsNotEmpty()
  growth_stage: string;
}