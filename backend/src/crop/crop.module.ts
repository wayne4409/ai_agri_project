import { Module } from '@nestjs/common';
import { HttpModule } from '@nestjs/axios';
import { CropController } from './crop.controller';
import { CropService } from './crop.service';

@Module({
  imports: [HttpModule],  // ✅ 這行是關鍵！
  controllers: [CropController],
  providers: [CropService],
})
export class CropModule {}
