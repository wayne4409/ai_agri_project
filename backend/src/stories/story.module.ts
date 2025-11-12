import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { StoryService } from './story.service';
import { StoryController } from './story.controller';
import { Story } from '../entities/story.entity';
import { Farmer } from '../entities/farmer.entity';
import { Crop } from '../entities/crop.entity';

@Module({
  imports: [
    // 讓這個模組可以操作 Story, Farmer, Crop 這三張資料表
    TypeOrmModule.forFeature([Story, Farmer, Crop]),
  ],
  controllers: [StoryController],
  providers: [StoryService],
})
export class StoryModule {}
