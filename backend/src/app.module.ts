import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { HttpModule } from '@nestjs/axios';
import { TypeOrmModule } from '@nestjs/typeorm';
import { CropModule } from './crop/crop.module';
import { Farmer } from './entities/farmer.entity';
import { Crop } from './entities/crop.entity';
import { Story } from './entities/story.entity';

@Module({
  imports: [
    ConfigModule.forRoot({
  isGlobal: true,
  envFilePath: '.env', // ✅ 新位置：直接在 backend 資料夾
}),
    HttpModule,
    TypeOrmModule.forRootAsync({
      inject: [ConfigService],
      useFactory: (cs: ConfigService) => ({
        type: 'mysql',
        host: cs.get('DB_HOST'),
        port: +cs.get('DB_PORT'),
        username: cs.get('DB_USER'),
        password: cs.get('DB_PASS'),
        database: cs.get('DB_NAME'),
        entities: [Farmer, Crop, Story],
        synchronize: false,
      }),
    }),
    CropModule,
  ],
})
export class AppModule {}
