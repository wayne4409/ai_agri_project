import { Controller, Post, Body } from '@nestjs/common';
import { CropService } from './crop.service';

@Controller('api/crop')
export class CropController {
  constructor(private readonly cropService: CropService) {}

  @Post('recommend')
  recommend(@Body() body: any) {
    return this.cropService.recommend(body);
  }
}
