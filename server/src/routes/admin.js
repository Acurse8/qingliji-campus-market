import { Router } from 'express';
import { db } from '../db.js';
import { adminRequired, HttpError, nowIso, toPositiveInt, wrap } from '../utils.js';
import { toItem, toUser } from '../serializers.js';
import { buildStats } from './stats.js';

export const adminRouter = Router();

const ITEM_SELECT = `
  SELECT i.*, u.nickname AS seller_nickname, u.avatar_color AS seller_color,
         u.campus AS seller_campus, u.contact AS seller_contact,
         (SELECT COUNT(*) FROM favorites f WHERE f.item_id = i.id) AS fav_count,
         (SELECT COUNT(*) FROM orders o WHERE o.item_id = i.id AND o.status IN ('pending', 'accepted')) AS active_order_count
  FROM items i
  JOIN users u ON u.id = i.seller_id
`;

adminRouter.use(adminRequired);

adminRouter.get(
  '/overview',
  wrap((req, res) => {
    const stats = buildStats();
    const recentItems = db
      .prepare(`${ITEM_SELECT} ORDER BY i.created_at DESC, i.id DESC LIMIT 8`)
      .all()
      .map(toItem);
    const recentUsers = db
      .prepare('SELECT * FROM users ORDER BY created_at DESC, id DESC LIMIT 8')
      .all()
      .map(toUser);
    const orderStatus = db
      .prepare('SELECT status, COUNT(*) AS count FROM orders GROUP BY status')
      .all()
      .map((row) => ({ status: row.status, count: Number(row.count) }));
    const itemStatus = db
      .prepare('SELECT status, COUNT(*) AS count FROM items GROUP BY status')
      .all()
      .map((row) => ({ status: row.status, count: Number(row.count) }));
    res.json({ ...stats, recentItems, recentUsers, orderStatus, itemStatus });
  }),
);

adminRouter.get(
  '/users',
  wrap((req, res) => {
    const rows = db
      .prepare(
        `SELECT u.*,
                (SELECT COUNT(*) FROM items i WHERE i.seller_id = u.id) AS item_count,
                (SELECT COUNT(*) FROM orders o WHERE o.buyer_id = u.id) AS order_count
         FROM users u ORDER BY u.created_at DESC, u.id DESC`,
      )
      .all();
    res.json({
      users: rows.map((row) => ({
        ...toUser(row),
        itemCount: Number(row.item_count || 0),
        orderCount: Number(row.order_count || 0),
      })),
    });
  }),
);

adminRouter.patch(
  '/items/:id/status',
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const status = String(req.body?.status || '').trim();
    if (!['on_sale', 'off_shelf'].includes(status)) {
      throw new HttpError(400, '管理员只能将物品上架或下架');
    }
    const item = db.prepare('SELECT * FROM items WHERE id = ?').get(id);
    if (!item) throw new HttpError(404, '闲置不存在');
    if (['reserved', 'sold'].includes(item.status)) {
      throw new HttpError(409, '已被预订或售出的闲置不能执行上下架操作');
    }
    db.prepare('UPDATE items SET status = ?, updated_at = ? WHERE id = ?').run(status, nowIso(), id);
    const row = db.prepare(`${ITEM_SELECT} WHERE i.id = ?`).get(id);
    res.json({ item: toItem(row) });
  }),
);
