import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { TypeOrmModule } from '@nestjs/typeorm';

// 載入您的功能模組
import { CropModule } from './crop/crop.module';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      envFilePath: '.env',
    }),
    
    // 載入所有功能模組
    CropModule,
  ],
  controllers: [], // 根模組通常沒有自己的 Controller
  providers: [],   // 根模組通常沒有自己的 Provider
})
export class AppModule {}

