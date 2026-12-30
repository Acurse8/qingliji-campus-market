import bcrypt from 'bcryptjs';
import { db } from './db.js';

const dayMs = 24 * 60 * 60 * 1000;
const ago = (days) => new Date(Date.now() - days * dayMs).toISOString();

const USERS = [
  { username: 'admin', password: 'admin123', nickname: '青鲤守卫', campus: '呈贡校区', contact: 'admin@qingliji.local', role: 'admin', color: '#0f5132' },
  { username: 'wangcan', password: '12345678', nickname: '王灿', campus: '呈贡校区', contact: '微信 wc_2024', role: 'user', color: '#1f7a5c' },
  { username: 'linxi', password: '12345678', nickname: '林溪', campus: '呈贡校区', contact: '微信 linxi_books', role: 'user', color: '#c97b2f' },
  { username: 'zhouyu', password: '12345678', nickname: '周屿', campus: '东陆校区', contact: '微信 zhouyu_bike', role: 'user', color: '#4a6fa5' },
  { username: 'susu', password: '12345678', nickname: '苏苏', campus: '呈贡校区', contact: '微信 susu_life', role: 'user', color: '#8a5a9e' },
];

const ITEMS = [
  {
    seller: 'wangcan', title: '高等数学（同济第七版）上下册', price: 28, originalPrice: 76,
    category: 'books', condition: 'good', campus: '呈贡校区', views: 86,
    description: '大一用过的同济第七版高数上下册，笔记都在铅笔里，可以擦掉。扉页有名字，内页无缺页，适合复习和刷题。呈贡校区当面交易，也可以送到宿舍楼下。',
  },
  {
    seller: 'linxi', title: '考研英语一 黄皮书 2015—2025 真题', price: 18, originalPrice: 89,
    category: 'books', condition: 'like_new', campus: '呈贡校区', views: 132,
    description: '真题册和解析都在，只做了前两套的阅读，其余干净。适合大三大四准备考研的同学，附赠自己整理的作文模板两张。',
  },
  {
    seller: 'linxi', title: 'iPad 第 9 代 64G Wi-Fi 版', price: 1650, originalPrice: 2499,
    category: 'digital', condition: 'good', campus: '呈贡校区', views: 268, status: 'sold',
    description: '深空灰，日常看网课记笔记，屏幕无划痕，边框有轻微使用痕迹。原装充电器，送保护壳和钢化膜，电池健康约 89%。已出，感谢同学支持。',
  },
  {
    seller: 'zhouyu', title: '罗技 M330 静音无线鼠标', price: 55, originalPrice: 109,
    category: 'digital', condition: 'like_new', campus: '东陆校区', views: 64,
    description: '图书馆复习神器，静音按键，带 USB 接收器，使用不到两个月。升级了鼠标所以出掉，成色接近全新。',
  },
  {
    seller: 'susu', title: '索尼 WH-CH720N 头戴降噪耳机', price: 320, originalPrice: 599,
    category: 'digital', condition: 'good', campus: '呈贡校区', views: 176,
    description: '降噪和续航都正常，耳罩无破损，头梁有正常使用痕迹。附原装收纳袋和充电线，可现场试听后再决定。',
  },
  {
    seller: 'zhouyu', title: '捷安特 ATX 660 山地车（带锁）', price: 680, originalPrice: 1698,
    category: 'sports', condition: 'good', campus: '呈贡校区', views: 203, status: 'reserved',
    description: '大一买的山地车，刚保养过，刹车灵敏，变速顺畅。送 U 型锁和车灯，适合校园通勤和环滇池骑行。已在和同学沟通交接时间。',
  },
  {
    seller: 'susu', title: '尤尼克斯羽毛球拍 双拍套装', price: 120, originalPrice: 260,
    category: 'sports', condition: 'like_new', campus: '东陆校区', views: 91,
    description: '只打过三次，拍线完好，送 6 只羽毛球和手胶。完美主义勿扰，东陆校区体育馆附近面交。',
  },
  {
    seller: 'linxi', title: '宿舍护眼小台灯（三档调光）', price: 20, originalPrice: 59,
    category: 'daily', condition: 'good', campus: '呈贡校区', views: 57,
    description: 'USB 供电，三档色温可调，亮度够写作业。灯杆角度可调，底座有轻微划痕，不影响使用。',
  },
  {
    seller: 'zhouyu', title: '加厚收纳箱 3 个装 45L', price: 15, originalPrice: 45,
    category: 'daily', condition: 'like_new', campus: '呈贡校区', views: 48,
    description: '搬宿舍时多买的，三个一起出，可折叠，盖子扣合正常。适合装书、衣服和杂物，单买也可聊。',
  },
  {
    seller: 'susu', title: '不锈钢电热水壶 1.5L', price: 25, originalPrice: 79,
    category: 'daily', condition: 'good', campus: '东陆校区', views: 39,
    description: '烧水快，自动断电正常，壶身干净无锈。因宿舍添置了饮水机所以出掉，附赠一小瓶柠檬酸除垢剂。',
  },
  {
    seller: 'zhouyu', title: '冬季加厚棉服 男款 L 码', price: 85, originalPrice: 299,
    category: 'clothing', condition: 'like_new', campus: '呈贡校区', views: 73,
    description: '去年冬天买的，穿了三四次，已干洗。黑色，宽松版型，内里加绒，昆明冬天完全够用。',
  },
  {
    seller: 'susu', title: '原创帆布托特包 九成新', price: 22, originalPrice: 69,
    category: 'clothing', condition: 'good', campus: '东陆校区', views: 44,
    description: '厚帆布，容量大，能装下 14 寸电脑和 A4 书。有一点轻微使用痕迹，已清洗干净。',
  },
  {
    seller: 'linxi', title: '民谣木吉他 41 寸（送背带）', price: 199, originalPrice: 520,
    category: 'hobby', condition: 'good', campus: '呈贡校区', views: 118,
    description: '新手入门琴，音准正常，面板有正常使用的小痕迹，不影响弹奏。送背带、变调夹和一本入门教材。',
  },
  {
    seller: 'susu', title: '多肉植物 带陶盆', price: 6, originalPrice: 18,
    category: 'daily', condition: 'brand_new', campus: '呈贡校区', views: 29,
    description: '自己叶插成功的小多肉，状态健康，带一个素色陶盆。毕业不想带走，找有缘人继续养。',
  },
  {
    seller: 'wangcan', title: '计算机网络（自顶向下方法 第 8 版）', price: 35, originalPrice: 89,
    category: 'books', condition: 'good', campus: '呈贡校区', views: 67,
    description: '专业课本，重点章节有少量划线和便利贴，附送自己的期末复习提纲。适合网络空间安全及计算机相关专业。',
  },
  {
    seller: 'zhouyu', title: '数位板 Wacom CTL-472', price: 149, originalPrice: 299,
    category: 'hobby', condition: 'good', campus: '东陆校区', views: 52, status: 'off_shelf',
    description: '画画和网课手写都很好用，压感正常，赠原装笔绳和三根备用笔芯。暂时下架，等我想好要不要留。',
  },
  {
    seller: 'linxi', title: 'Kindle Paperwhite 4 8G', price: 260, originalPrice: 998,
    category: 'digital', condition: 'good', campus: '呈贡校区', views: 154,
    description: '看书为主，屏幕无划痕，续航正常，已重置出厂设置。送一个磁吸保护套，适合喜欢看电子书的同学。',
  },
];

export function seedAll() {
  const insertUser = db.prepare(`
    INSERT INTO users (username, password_hash, nickname, campus, contact, role, avatar_color, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
  `);
  const userIds = {};
  USERS.forEach((u, index) => {
    const result = insertUser.run(
      u.username,
      bcrypt.hashSync(u.password, 10),
      u.nickname,
      u.campus,
      u.contact,
      u.role,
      u.color,
      ago(30 - index * 2),
    );
    userIds[u.username] = Number(result.lastInsertRowid);
  });

  const insertItem = db.prepare(`
    INSERT INTO items (seller_id, title, description, price, original_price, category, condition, campus, image, status, views, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  const itemIds = [];
  ITEMS.forEach((item, index) => {
    const createdAt = ago(14 - index * 0.6);
    const result = insertItem.run(
      userIds[item.seller],
      item.title,
      item.description,
      item.price,
      item.originalPrice ?? null,
      item.category,
      item.condition,
      item.campus,
      null,
      item.status || 'on_sale',
      item.views,
      createdAt,
      createdAt,
    );
    itemIds.push(Number(result.lastInsertRowid));
  });
  const itemId = (titlePrefix) => {
    const idx = ITEMS.findIndex((i) => i.title.startsWith(titlePrefix));
    return itemIds[idx];
  };

  const insertFavorite = db.prepare(
    'INSERT INTO favorites (user_id, item_id, created_at) VALUES (?, ?, ?)',
  );
  insertFavorite.run(userIds.wangcan, itemId('iPad'), ago(7));
  insertFavorite.run(userIds.wangcan, itemId('捷安特'), ago(4));
  insertFavorite.run(userIds.wangcan, itemId('索尼'), ago(3));
  insertFavorite.run(userIds.wangcan, itemId('民谣木吉他'), ago(2));
  insertFavorite.run(userIds.linxi, itemId('高等数学'), ago(5));
  insertFavorite.run(userIds.susu, itemId('Kindle'), ago(1));

  const insertOrder = db.prepare(`
    INSERT INTO orders (item_id, buyer_id, seller_id, status, message, reply, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
  `);
  insertOrder.run(
    itemId('iPad'), userIds.wangcan, userIds.linxi, 'completed',
    '同学你好，想收来上网课记笔记，可以今晚在呈贡校区图书馆门口面交吗？',
    '可以，今晚八点图书馆门口见，记得带充电器试试。',
    ago(7), ago(5),
  );
  insertOrder.run(
    itemId('捷安特'), userIds.wangcan, userIds.zhouyu, 'accepted',
    '想收来平时去实验室通勤，周末方便看车吗？',
    '周六下午可以，在呈贡校区东门见，试骑满意再确认。',
    ago(2), ago(1),
  );

  const insertMessage = db.prepare(`
    INSERT INTO messages (item_id, sender_id, receiver_id, content, read_at, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
  `);
  insertMessage.run(
    itemId('iPad'), userIds.wangcan, userIds.linxi,
    '同学你好，iPad 还在吗？屏幕有没有划痕呀？', ago(7), ago(7),
  );
  insertMessage.run(
    itemId('iPad'), userIds.linxi, userIds.wangcan,
    '在的，屏幕一直贴膜使用，基本无划痕，可以当面验机。', ago(6), ago(6),
  );
  insertMessage.run(
    itemId('捷安特'), userIds.wangcan, userIds.zhouyu,
    '车闸和变速都正常吗？送不送车锁？', ago(2), ago(2),
  );
  insertMessage.run(
    itemId('捷安特'), userIds.zhouyu, userIds.wangcan,
    '都正常，刚保养过，U 型锁和车灯一起送。', ago(1), ago(1),
  );
  insertMessage.run(
    itemId('索尼'), userIds.wangcan, userIds.susu,
    '耳机还在吗？可以插线用吗？', null, ago(0.4),
  );
}

export function seedIfEmpty() {
  const row = db.prepare('SELECT COUNT(*) AS count FROM users').get();
  if (Number(row.count) > 0) return false;
  seedAll();
  return true;
}

export function resetAndSeed() {
  db.exec('DELETE FROM messages; DELETE FROM orders; DELETE FROM favorites; DELETE FROM items; DELETE FROM users;');
  db.exec("DELETE FROM sqlite_sequence WHERE name IN ('users', 'items', 'orders', 'messages');");
  seedAll();
}
