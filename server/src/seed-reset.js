import { initDb } from './db.js';
import { resetAndSeed } from './seed.js';

initDb();
resetAndSeed();
console.log('已重置数据库并写入演示数据：server/data/qingliji.db');
