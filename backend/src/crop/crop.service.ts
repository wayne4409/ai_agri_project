// backend/src/crop/crop.service.ts (已更新)

import {
  Injectable,
  InternalServerErrorException,
  Logger,
  OnModuleInit,
} from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { firstValueFrom } from 'rxjs';
import { RecommendCropDto } from './dto/recommend-crop.dto';
import { AxiosError } from 'axios';
import { IrrigationAdviceDto } from './dto/irrigation-advice.dto'; // ✅ [新增] 導入 DTO

@Injectable()
export class CropService implements OnModuleInit {
  private readonly logger = new Logger(CropService.name);
  private modelBaseUrl: string;

  constructor(
    private readonly http: HttpService,
    private readonly config: ConfigService,
  ) {}

  onModuleInit() {
    const baseUrl = this.config.get<string>('MODEL_BASE_URL');
    if (!baseUrl) {
      this.logger.error('MODEL_BASE_URL 未在 .env 中設定！');
      throw new InternalServerErrorException('模型服務 URL 未設定');
    }
    this.modelBaseUrl = baseUrl;
    this.logger.log(`模型服務 URL 已設定為: ${this.modelBaseUrl}`);
  }

  /**
   * V3 作物推薦 (混合系統)
   */
  async recommend(body: RecommendCropDto) {
    return this._callFlaskApiPost('/predict/crop', body);
  }

  /**
   * V3 獲取價格預測服務
   */
  async getPricePrediction(cropName?: string) {
    const params = cropName ? { crop: cropName } : undefined;
    return this._callFlaskApiGet('/predict/price', params);
  }

  // --- ✅ V3 灌溉決策服務 (已新增) ---
  async getIrrigationAdvice(body: IrrigationAdviceDto) {
    // 直接將驗證過的 DTO 轉發給 Flask
    return this._callFlaskApiPost('/predict/irrigation', body);
  }

  // --- 私有輔助函式 ---

  /**
   * 呼叫 Flask 服務的 POST 共用函式
   */
  private async _callFlaskApiPost(endpoint: string, payload: unknown) {
    const url = `${this.modelBaseUrl}${endpoint}`;
    try {
      // POST 請求
      const { data } = await firstValueFrom(this.http.post(url, payload));
      return data;
    } catch (error) {
      this._handleFlaskError(error, 'POST', url);
    }
  }

  /**
   * 呼叫 Flask 服務的 GET 共用函式
   */
  private async _callFlaskApiGet(
    endpoint: string,
    params: unknown = undefined,
  ) {
    const url = `${this.modelBaseUrl}${endpoint}`;
    try {
      // GET 請求，並傳入 params 作為 query string
      const { data } = await firstValueFrom(
        this.http.get(url, { params: params }),
      );
      return data;
    } catch (error) {
      this._handleFlaskError(error, 'GET', url);
    }
  }

  /**
   * 統一的錯誤處理函式
   */
  private _handleFlaskError(error: unknown, method: string, url: string) {
    const axiosError = error as AxiosError;

    const responseData = axiosError.response?.data as { error?: string };
    const status = axiosError.response?.status;
    const message = responseData?.error || axiosError.message || '未知 Flask 錯誤';

    this.logger.error(
      `呼叫 Flask ${method} ${url} 失敗 (狀態: ${status}): ${message}`,
      axiosError.stack,
    );
    throw new InternalServerErrorException(`模型服務錯誤: ${message}`);
  }
}