import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity('crops')
export class Crop {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  name: string;

  @Column({ name: 'farmer_id' })
  farmerId: number;

  @Column({ nullable: true })
  planting_date: Date;

  @Column({ nullable: true })
  harvest_date: Date;

  @Column({ nullable: true })
  method: string;

  @Column({ nullable: true })
  image_url: string;
}
