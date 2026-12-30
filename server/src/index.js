import 'dotenv/config';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express from 'express';
import cors from 'cors';

import { initDb } from './db.js';
import { seedIfEmpty } from './seed.js';
import { HttpError } from './utils.js';
import { authRouter } from './routes/auth.js';
import { itemsRouter } from './routes/items.js';
import { favoritesRouter } from './routes/favorites.js';
import { ordersRouter } from './routes/orders.js';
import { messagesRouter } from './routes/messages.js';
import { statsRouter } from './routes/stats.js';
import { adminRouter } from './routes/admin.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
initDb();
const seeded = seedIfEmpty();

const app = express();
const PORT = Number(process.env.PORT) || 3001;

app.use(cors());
app.use(express.json({ limit: '1mb' }));
app.use((req, res, next) => {
  const startedAt = Date.now();
  res.on('finish', () => {
    console.log(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - startedAt}ms`);
  });
  next();
});

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', service: 'qingliji-api', time: new Date().toISOString() });
});

app.use('/api/auth', authRouter);
app.use('/api/items', itemsRouter);
app.use('/api/favorites', favoritesRouter);
app.use('/api/orders', ordersRouter);
app.use('/api/messages', messagesRouter);
app.use('/api/stats', statsRouter);
app.use('/api/admin', adminRouter);

app.use('/api', (req, res) => {
  res.status(404).json({ message: '接口不存在' });
});

const webDist = path.resolve(__dirname, '../../web/dist');
if (fs.existsSync(webDist)) {
  app.use(express.static(webDist));
  app.get(/^(?!\/api).*/, (req, res) => {
    res.sendFile(path.join(webDist, 'index.html'));
  });
}

app.use((err, req, res, next) => {
  if (res.headersSent) return next(err);
  if (err instanceof HttpError) {
    return res.status(err.status).json({ message: err.message });
  }
  if (err?.type === 'entity.parse.failed') {
    return res.status(400).json({ message: '请求体不是合法的 JSON' });
  }
  console.error('[server error]', err);
  return res.status(500).json({ message: '服务器内部错误，请稍后再试' });
});

app.listen(PORT, () => {
  console.log(`青鲤集 API 已启动: http://localhost:${PORT}`);
  console.log(`演示库${seeded ? '已写入种子数据' : '已存在，跳过种子数据'}`);
  if (fs.existsSync(webDist)) console.log(`前端构建产物已挂载: ${webDist}`);
});
