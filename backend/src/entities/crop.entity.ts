import { Entity, PrimaryGeneratedColumn, Column, ManyToOne, OneToMany } from 'typeorm';
import { Farmer } from './farmer.entity';
import { Story } from './story.entity';

@Entity()
export class Crop {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ length: 100 })
  name: string; // 例如: "玉女番茄 (批號 2024-S1)"

  @Column()
  description: string;

  // 關聯：多個 Crop 屬於一個 Farmer
  @ManyToOne(() => Farmer, (farmer) => farmer.crops, { nullable: false })
  farmer: Farmer;

  // 關聯：一個 Crop 可以有多個 Story (種植紀錄)
  @OneToMany(() => Story, (story) => story.crop)
  stories: Story[];
}

