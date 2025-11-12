import { Injectable, InternalServerErrorException, Logger, OnModuleInit } from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { firstValueFrom } from 'rxjs';
import { RecommendCropDto } from './dto/recommend-crop.dto';
import { AxiosError } from 'axios';

@Injectable()
export class CropService implements OnModuleInit {
  private readonly logger = new Logger(CropService.name);
  private modelBaseUrl: string;

  constructor(
    private readonly http: HttpService,
    private readonly config: ConfigService,
  ) {}

  /**
   * 模組初始化時，從 .env 讀取 Flask URL
   */
  onModuleInit() {
    // ! 修正 'string | undefined' 錯誤
    const baseUrl = this.config.get<string>('MODEL_BASE_URL');
    if (!baseUrl) {
      this.logger.error('MODEL_BASE_URL 未在 .env 中設定！');
      throw new InternalServerErrorException('模型服務 URL 未設定');
    }
    this.modelBaseUrl = baseUrl;
    this.logger.log(`模型服務 URL 已設定為: ${this.modelBaseUrl}`);
  }

  /**
   * V2 作物推薦 (專家系統)
   */
  async recommend(body: RecommendCropDto) {
    return this._callFlaskApi('/predict/crop', body);
  }

  // --- V3 價格預測相關服務 (已移除) ---

  /**
   * 呼叫 Flask 服務的共用函式
   */
  private async _callFlaskApi(endpoint: string, payload: unknown) {
    const url = `${this.modelBaseUrl}${endpoint}`;
    try {
      const { data } = await firstValueFrom(this.http.post(url, payload));
      return data;
    } catch (error) {
      const axiosError = error as AxiosError;
      
      // ! 修正 'unknown' 型別錯誤
      const responseData = axiosError.response?.data as { error?: string };
      const status = axiosError.response?.status;
      const message = responseData?.error || axiosError.message || '未知 Flask 錯誤';

      this.logger.error(
        `呼叫 Flask ${url} 失敗 (狀態: ${status}): ${message}`,
        axiosError.stack,
      );
      throw new InternalServerErrorException(
        `模型服務錯誤: ${message}`,
      );
    }
  }
}