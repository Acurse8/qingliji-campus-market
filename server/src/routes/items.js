import { Router } from 'express';
import { db } from '../db.js';
import {
  CAMPUSES,
  CATEGORY_KEYS,
  CONDITION_KEYS,
  ITEM_STATUSES,
} from '../constants.js';
import { toItem } from '../serializers.js';
import {
  HttpError,
  authOptional,
  authRequired,
  nowIso,
  requireString,
  toPositiveInt,
  wrap,
} from '../utils.js';

export const itemsRouter = Router();

const ITEM_SELECT = `
  SELECT i.*, u.nickname AS seller_nickname, u.avatar_color AS seller_color,
         u.campus AS seller_campus, u.contact AS seller_contact,
         (SELECT COUNT(*) FROM favorites f WHERE f.item_id = i.id) AS fav_count,
         (SELECT COUNT(*) FROM orders o WHERE o.item_id = i.id AND o.status IN ('pending', 'accepted')) AS active_order_count
  FROM items i
  JOIN users u ON u.id = i.seller_id
`;

const SORT_SQL = {
  latest: 'i.created_at DESC, i.id DESC',
  price_asc: 'i.price ASC, i.id DESC',
  price_desc: 'i.price DESC, i.id DESC',
  hot: 'i.views DESC, i.id DESC',
};

function parseItemInput(body, existing = null) {
  const source = {
    title: existing?.title,
    description: existing?.description,
    price: existing?.price,
    originalPrice: existing?.original_price,
    category: existing?.category,
    condition: existing?.condition,
    campus: existing?.campus,
    image: existing?.image,
    ...body,
  };
  const title = requireString(source.title, '标题', 2, 60);
  const description = requireString(source.description, '描述', 5, 1000);
  const price = Number(source.price);
  if (!Number.isFinite(price) || price < 0 || price > 999999) {
    throw new HttpError(400, '价格需为 0 到 999999 之间的数字');
  }
  let originalPrice = null;
  if (source.originalPrice !== null && source.originalPrice !== undefined && source.originalPrice !== '') {
    originalPrice = Number(source.originalPrice);
    if (!Number.isFinite(originalPrice) || originalPrice < 0 || originalPrice > 999999) {
      throw new HttpError(400, '原价需为 0 到 999999 之间的数字');
    }
  }
  const category = String(source.category || '');
  if (!CATEGORY_KEYS.includes(category)) throw new HttpError(400, '请选择正确的物品分类');
  const condition = String(source.condition || '');
  if (!CONDITION_KEYS.includes(condition)) throw new HttpError(400, '请选择正确的成色');
  const campus = String(source.campus || '');
  if (!CAMPUSES.includes(campus)) throw new HttpError(400, '请选择正确的校区');
  let image = null;
  if (source.image !== null && source.image !== undefined && String(source.image).trim() !== '') {
    image = String(source.image).trim();
    if (image.length > 500) throw new HttpError(400, '图片地址不能超过 500 个字符');
    if (!/^https?:\/\//i.test(image) && !image.startsWith('/')) {
      throw new HttpError(400, '图片地址需以 http(s):// 或 / 开头');
    }
  }
  return { title, description, price, originalPrice, category, condition, campus, image };
}

itemsRouter.get(
  '/',
  authOptional,
  wrap((req, res) => {
    const where = [];
    const params = [];
    const status = req.query.status === 'sold' ? 'sold' : 'on_sale';
    where.push('i.status = ?');
    params.push(status);

    const q = String(req.query.q || '').trim();
    if (q) {
      where.push('(i.title LIKE ? OR i.description LIKE ?)');
      params.push(`%${q}%`, `%${q}%`);
    }
    const category = String(req.query.category || '').trim();
    if (category && CATEGORY_KEYS.includes(category)) {
      where.push('i.category = ?');
      params.push(category);
    }
    const condition = String(req.query.condition || '').trim();
    if (condition && CONDITION_KEYS.includes(condition)) {
      where.push('i.condition = ?');
      params.push(condition);
    }
    const campus = String(req.query.campus || '').trim();
    if (campus && CAMPUSES.includes(campus)) {
      where.push('i.campus = ?');
      params.push(campus);
    }

    const page = toPositiveInt(req.query.page, 1);
    const pageSize = Math.min(toPositiveInt(req.query.pageSize, 12), 48);
    const orderBy = SORT_SQL[String(req.query.sort || 'latest')] || SORT_SQL.latest;
    const whereSql = where.length ? `WHERE ${where.join(' AND ')}` : '';

    const total = Number(
      db.prepare(`SELECT COUNT(*) AS count FROM items i ${whereSql}`).get(...params).count,
    );
    const rows = db
      .prepare(`${ITEM_SELECT} ${whereSql} ORDER BY ${orderBy} LIMIT ? OFFSET ?`)
      .all(...params, pageSize, (page - 1) * pageSize);

    res.json({
      items: rows.map(toItem),
      total,
      page,
      pageSize,
      totalPages: Math.max(1, Math.ceil(total / pageSize)),
    });
  }),
);

itemsRouter.get(
  '/mine',
  authRequired,
  wrap((req, res) => {
    const where = ['i.seller_id = ?'];
    const params = [req.user.id];
    const status = String(req.query.status || '').trim();
    if (status && ITEM_STATUSES.includes(status)) {
      where.push('i.status = ?');
      params.push(status);
    }
    const rows = db
      .prepare(`${ITEM_SELECT} WHERE ${where.join(' AND ')} ORDER BY i.created_at DESC, i.id DESC`)
      .all(...params);
    res.json({ items: rows.map(toItem) });
  }),
);

itemsRouter.get(
  '/:id',
  authOptional,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const current = db.prepare('SELECT id FROM items WHERE id = ?').get(id);
    if (!current) throw new HttpError(404, '这件闲置不存在或已被删除');
    db.prepare('UPDATE items SET views = views + 1 WHERE id = ?').run(id);
    const row = db.prepare(`${ITEM_SELECT} WHERE i.id = ?`).get(id);
    const related = db
      .prepare(
        `${ITEM_SELECT} WHERE i.status = 'on_sale' AND i.category = ? AND i.id != ? ORDER BY i.created_at DESC LIMIT 4`,
      )
      .all(row.category, id);
    const isFavorite = req.user
      ? Boolean(
          db
            .prepare('SELECT 1 AS found FROM favorites WHERE user_id = ? AND item_id = ?')
            .get(req.user.id, id),
        )
      : false;
    res.json({
      item: { ...toItem(row), isFavorite },
      seller: {
        id: row.seller_id,
        nickname: row.seller_nickname,
        campus: row.seller_campus,
        avatarColor: row.seller_color,
        contact: req.user ? row.seller_contact : '',
      },
      related: related.map(toItem),
    });
  }),
);

itemsRouter.post(
  '/',
  authRequired,
  wrap((req, res) => {
    const input = parseItemInput(req.body ?? {});
    const now = nowIso();
    const result = db
      .prepare(
        `INSERT INTO items (seller_id, title, description, price, original_price, category, condition, campus, image, status, views, created_at, updated_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'on_sale', 0, ?, ?)`,
      )
      .run(
        req.user.id,
        input.title,
        input.description,
        input.price,
        input.originalPrice,
        input.category,
        input.condition,
        input.campus,
        input.image,
        now,
        now,
      );
    const row = db.prepare(`${ITEM_SELECT} WHERE i.id = ?`).get(Number(result.lastInsertRowid));
    res.status(201).json({ item: toItem(row) });
  }),
);

itemsRouter.put(
  '/:id',
  authRequired,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const existing = db.prepare('SELECT * FROM items WHERE id = ?').get(id);
    if (!existing) throw new HttpError(404, '这件闲置不存在或已被删除');
    if (existing.seller_id !== req.user.id && req.user.role !== 'admin') {
      throw new HttpError(403, '只能编辑自己发布的闲置');
    }
    if (['reserved', 'sold'].includes(existing.status) && req.user.role !== 'admin') {
      throw new HttpError(409, '已被预订或售出的闲置不能编辑');
    }
    const input = parseItemInput(req.body ?? {}, existing);
    db.prepare(
      `UPDATE items SET title = ?, description = ?, price = ?, original_price = ?, category = ?, condition = ?, campus = ?, image = ?, updated_at = ?
       WHERE id = ?`,
    ).run(
      input.title,
      input.description,
      input.price,
      input.originalPrice,
      input.category,
      input.condition,
      input.campus,
      input.image,
      nowIso(),
      id,
    );
    const row = db.prepare(`${ITEM_SELECT} WHERE i.id = ?`).get(id);
    res.json({ item: toItem(row) });
  }),
);

itemsRouter.patch(
  '/:id/status',
  authRequired,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const status = String(req.body?.status || '').trim();
    if (!['on_sale', 'off_shelf'].includes(status)) {
      throw new HttpError(400, '只能将闲置上架或下架');
    }
    const existing = db.prepare('SELECT * FROM items WHERE id = ?').get(id);
    if (!existing) throw new HttpError(404, '这件闲置不存在或已被删除');
    if (existing.seller_id !== req.user.id && req.user.role !== 'admin') {
      throw new HttpError(403, '只能操作自己发布的闲置');
    }
    if (['reserved', 'sold'].includes(existing.status)) {
      throw new HttpError(409, '已被预订或售出的闲置不能上下架');
    }
    db.prepare('UPDATE items SET status = ?, updated_at = ? WHERE id = ?').run(status, nowIso(), id);
    const row = db.prepare(`${ITEM_SELECT} WHERE i.id = ?`).get(id);
    res.json({ item: toItem(row) });
  }),
);

itemsRouter.delete(
  '/:id',
  authRequired,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const existing = db.prepare('SELECT * FROM items WHERE id = ?').get(id);
    if (!existing) throw new HttpError(404, '这件闲置不存在或已被删除');
    if (existing.seller_id !== req.user.id && req.user.role !== 'admin') {
      throw new HttpError(403, '只能删除自己发布的闲置');
    }
    const orderCount = Number(
      db.prepare('SELECT COUNT(*) AS count FROM orders WHERE item_id = ?').get(id).count,
    );
    if (orderCount > 0) {
      throw new HttpError(409, '这件闲置已有订单记录，不能删除，可以选择下架');
    }
    db.prepare('DELETE FROM items WHERE id = ?').run(id);
    res.json({ success: true });
  }),
);

itemsRouter.post(
  '/:id/favorite',
  authRequired,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const item = db.prepare('SELECT id FROM items WHERE id = ?').get(id);
    if (!item) throw new HttpError(404, '这件闲置不存在或已被删除');
    const existing = db
      .prepare('SELECT 1 AS found FROM favorites WHERE user_id = ? AND item_id = ?')
      .get(req.user.id, id);
    if (existing) {
      db.prepare('DELETE FROM favorites WHERE user_id = ? AND item_id = ?').run(req.user.id, id);
    } else {
      db.prepare('INSERT INTO favorites (user_id, item_id, created_at) VALUES (?, ?, ?)').run(
        req.user.id,
        id,
        nowIso(),
      );
    }
    const count = Number(
      db.prepare('SELECT COUNT(*) AS count FROM favorites WHERE item_id = ?').get(id).count,
    );
    res.json({ favorited: !existing, count });
  }),
);
