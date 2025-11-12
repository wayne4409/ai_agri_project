import { IsNotEmpty, IsString, IsUUID, IsOptional, IsUrl } from 'class-validator';

export class CreateStoryDto {
  @IsString()
  @IsNotEmpty()
  title: string;

  @IsString()
  @IsNotEmpty()
  content: string;

  @IsUrl()
  @IsOptional() // imageUrl 是可選的
  imageUrl?: string;

  @IsUUID()
  @IsNotEmpty()
  farmerId: string; // 必須告訴我們這篇故事是哪個農民寫的

  @IsUUID()
  @IsNotEmpty()
  cropId: string; // 必須告訴我們這篇故事是關於哪個作物的
}
