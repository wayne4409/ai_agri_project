import { Entity, PrimaryGeneratedColumn, Column, OneToMany } from 'typeorm';
import { Crop } from './crop.entity';
import { Story } from './story.entity';

@Entity()
export class Farmer {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ length: 100 })
  name: string;

  @Column({ unique: true })
  email: string;

  // 關聯：一個 Farmer 可以有多個 Crop
  @OneToMany(() => Crop, (crop) => crop.farmer)
  crops: Crop[];

  // 關聯：一個 Farmer 可以有多個 Story
  @OneToMany(() => Story, (story) => story.farmer)
  stories: Story[];
}

