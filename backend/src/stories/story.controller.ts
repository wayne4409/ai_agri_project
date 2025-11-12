import { Controller, Get, Post, Body, Param, ParseUUIDPipe, ValidationPipe } from '@nestjs/common';
import { StoryService } from './story.service';
import { CreateStoryDto } from './dto/create-story.dto';

@Controller('api/stories') // API 路由前綴
export class StoryController {
  constructor(private readonly storyService: StoryService) {}

  /**
   * API: POST /api/stories
   * 建立一則新故事 (給農民儀表板使用)
   */
  @Post()
  create(@Body(new ValidationPipe()) createStoryDto: CreateStoryDto) {
    // ValidationPipe 會自動使用 DTO 驗證傳入的 body
    return this.storyService.create(createStoryDto);
  }

  /**
   * API: GET /api/stories/:id
   * 查詢一則故事 (給消費者掃 QR Code 使用)
   */
  @Get(':id')
  findOne(@Param('id', ParseUUIDPipe) id: string) {
    // ParseUUIDPipe 會自動驗證 ID 是否為合法的 UUID 格式
    return this.storyService.findOne(id);
  }
}
