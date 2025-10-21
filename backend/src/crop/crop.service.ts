import { Injectable } from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { firstValueFrom } from 'rxjs';

@Injectable()
export class CropService {
  constructor(private http: HttpService, private config: ConfigService) {}

  async recommend(payload: any) {
  const base = this.config.get('MODEL_BASE');
  const { data } = await firstValueFrom(this.http.post(`${base}/predict/crop`, payload));
  return data;
}

}
