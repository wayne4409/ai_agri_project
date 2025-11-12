import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { TypeOrmModule } from '@nestjs/typeorm';

// 載入您的功能模組
import { CropModule } from './crop/crop.module';
import { StoryModule } from './stories/story.module'; // <-- ✅ 1. 匯入新模組

// 載入您的所有資料庫實體 (Entities)
import { Farmer } from './entities/farmer.entity';
import { Crop } from './entities/crop.entity';
import { Story } from './entities/story.entity';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      envFilePath: '.env',
    }),
    
    TypeOrmModule.forRootAsync({
      imports: [ConfigModule],
      inject: [ConfigService],
      useFactory: (cs: ConfigService) => ({
        type: 'mysql',
        host: cs.get<string>('DB_HOST'),
        port: cs.get<number>('DB_PORT') || 3306,
        username: cs.get<string>('DB_USER'),
        password: cs.get<string>('DB_PASS'),
        database: cs.get<string>('DB_NAME'),
        entities: [Farmer, Crop, Story], // 確保所有 entities 都在這裡
        synchronize: true, // 在開發階段保持開啟
      }),
    }),
    
    // 載入所有功能模組
    CropModule,
    StoryModule, // <-- ✅ 2. 在 imports 陣列中註冊
  ],
  controllers: [], // 根模組通常沒有自己的 Controller
  providers: [],   // 根模組通常沒有自己的 Provider
})
export class AppModule {}

