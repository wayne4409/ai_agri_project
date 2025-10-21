import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // ✅ 加這行：開啟 CORS
  app.enableCors({
    origin: '*', // 或指定 'http://localhost:xxxxx'（你的 Flutter Web 執行位址）
    methods: 'GET,HEAD,PUT,PATCH,POST,DELETE',
    credentials: true,
  });

  await app.listen(process.env.PORT || 3000);
}
bootstrap();
