import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  ManyToOne,
  CreateDateColumn,
} from 'typeorm';
import { Farmer } from './farmer.entity';
import { Crop } from './crop.entity';

@Entity()
export class Story {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ length: 200 })
  title: string; // 故事標題，例如："第一週：下種與施肥"

  @Column('text')
  content: string; // 故事內容

  @Column({ nullable: true })
  imageUrl: string; // 相關照片 (可選)

  @CreateDateColumn()
  createdAt: Date; // 建立日期

  // 關聯：多個 Story 屬於一個 Farmer
  @ManyToOne(() => Farmer, (farmer) => farmer.stories, { nullable: false })
  farmer: Farmer;

  // 關聯：多個 Story 屬於一個 Crop
  @ManyToOne(() => Crop, (crop) => crop.stories, { nullable: false })
  crop: Crop;
}

