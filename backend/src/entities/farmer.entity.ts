import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity('farmers')
export class Farmer {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  name: string;

  @Column({ nullable: true })
  location: string;

  @Column({ nullable: true })
  contact: string;

  @Column({ name: 'password_hash', nullable: true })
  passwordHash: string;
}
