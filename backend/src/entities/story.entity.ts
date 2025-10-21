import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity('stories')
export class Story {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ name: 'crop_id' })
  cropId: number;

  @Column('text')
  story_text: string;

  @Column({ nullable: true })
  video_url: string;

  @Column({ name: 'created_at', default: () => 'CURRENT_TIMESTAMP' })
  createdAt: Date;
}
