import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Story } from '../entities/story.entity';
import { Farmer } from '../entities/farmer.entity';
import { Crop } from '../entities/crop.entity';
import { CreateStoryDto } from './dto/create-story.dto';

@Injectable()
export class StoryService {
  constructor(
    @InjectRepository(Story)
    private readonly storyRepository: Repository<Story>,
    @InjectRepository(Farmer)
    private readonly farmerRepository: Repository<Farmer>,
    @InjectRepository(Crop)
    private readonly cropRepository: Repository<Crop>,
  ) {}

  /**
   * 建立一則新故事
   */
  async create(createStoryDto: CreateStoryDto): Promise<Story> {
    const { title, content, imageUrl, farmerId, cropId } = createStoryDto;

    // 驗證 Farmer 和 Crop 是否真的存在
    const farmer = await this.farmerRepository.findOneBy({ id: farmerId });
    if (!farmer) {
      throw new NotFoundException(`ID 為 ${farmerId} 的農民不存在`);
    }

    const crop = await this.cropRepository.findOneBy({ id: cropId });
    if (!crop) {
      throw new NotFoundException(`ID 為 ${cropId} 的作物不存在`);
    }

    // 建立新故事
    const newStory = this.storyRepository.create({
      title,
      content,
      imageUrl,
      farmer, // 傳入完整的 Farmer 物件
      crop,   // 傳入完整的 Crop 物件
    });

    // 儲存到資料庫
    return this.storyRepository.save(newStory);
  }

  /**
   * 透過 ID 查詢一則故事（給消費者掃 QR Code 用的）
   * 我們同時載入關聯的 Farmer 和 Crop 資訊
   */
  async findOne(id: string): Promise<Story> {
    const story = await this.storyRepository.findOne({
      where: { id },
      relations: ['farmer', 'crop'], // 關鍵：同時抓取 farmer 和 crop 的資料
    });

    if (!story) {
      throw new NotFoundException(`ID 為 ${id} 的故事不存在`);
    }
    return story;
  }

  // (未來我們還會在這裡新增 findAll, update, delete 等功能)
}
