import { Router } from 'express';
import { db } from '../db.js';
import { toOrder } from '../serializers.js';
import { HttpError, authRequired, nowIso, toPositiveInt, wrap } from '../utils.js';

export const ordersRouter = Router();

const ORDER_SELECT = `
  SELECT o.*, i.title AS item_title, i.category AS item_category, i.image AS item_image,
         i.price AS item_price, i.status AS item_status,
         b.nickname AS buyer_nickname, b.avatar_color AS buyer_color,
         s.nickname AS seller_nickname, s.avatar_color AS seller_color
  FROM orders o
  JOIN items i ON i.id = o.item_id
  JOIN users b ON b.id = o.buyer_id
  JOIN users s ON s.id = o.seller_id
`;

function getOrder(id) {
  return db.prepare(`${ORDER_SELECT} WHERE o.id = ?`).get(id);
}

ordersRouter.get(
  '/',
  authRequired,
  wrap((req, res) => {
    const rows = db
      .prepare(
        `${ORDER_SELECT} WHERE o.buyer_id = ? OR o.seller_id = ? ORDER BY o.created_at DESC, o.id DESC`,
      )
      .all(req.user.id, req.user.id);
    res.json({ orders: rows.map((row) => toOrder(row, req.user.id)) });
  }),
);

ordersRouter.post(
  '/',
  authRequired,
  wrap((req, res) => {
    const body = req.body ?? {};
    const itemId = toPositiveInt(body.itemId, 0);
    const message = String(body.message || '').trim();
    if (message.length > 300) throw new HttpError(400, '留言不能超过 300 个字符');
    const item = db.prepare('SELECT * FROM items WHERE id = ?').get(itemId);
    if (!item) throw new HttpError(404, '这件闲置不存在或已被删除');
    if (item.status !== 'on_sale') throw new HttpError(409, '这件闲置当前不可预订');
    if (item.seller_id === req.user.id) throw new HttpError(400, '不能预订自己发布的闲置');
    const active = db
      .prepare(
        "SELECT id FROM orders WHERE item_id = ? AND status IN ('pending', 'accepted') LIMIT 1",
      )
      .get(itemId);
    if (active) throw new HttpError(409, '这件闲置已有同学正在沟通，换一件看看？');

    const now = nowIso();
    const result = db
      .prepare(
        `INSERT INTO orders (item_id, buyer_id, seller_id, status, message, reply, created_at, updated_at)
         VALUES (?, ?, ?, 'pending', ?, '', ?, ?)`,
      )
      .run(itemId, req.user.id, item.seller_id, message, now, now);
    res.status(201).json({ order: toOrder(getOrder(Number(result.lastInsertRowid)), req.user.id) });
  }),
);

ordersRouter.patch(
  '/:id',
  authRequired,
  wrap((req, res) => {
    const id = toPositiveInt(req.params.id, 0);
    const order = db.prepare('SELECT * FROM orders WHERE id = ?').get(id);
    if (!order) throw new HttpError(404, '订单不存在');
    const isBuyer = order.buyer_id === req.user.id;
    const isSeller = order.seller_id === req.user.id;
    if (!isBuyer && !isSeller) throw new HttpError(403, '无权操作该订单');
    const action = String(req.body?.action || '').trim();
    const item = db.prepare('SELECT * FROM items WHERE id = ?').get(order.item_id);
    const now = nowIso();

    if (action === 'accept') {
      if (!isSeller) throw new HttpError(403, '只有卖家可以接受预订');
      if (order.status !== 'pending') throw new HttpError(409, '当前订单状态不能接受');
      if (item.status !== 'on_sale') throw new HttpError(409, '物品当前状态无法接受预订');
      db.prepare("UPDATE orders SET status = 'accepted', updated_at = ? WHERE id = ?").run(now, id);
      db.prepare("UPDATE items SET status = 'reserved', updated_at = ? WHERE id = ?").run(now, item.id);
    } else if (action === 'reject') {
      if (!isSeller) throw new HttpError(403, '只有卖家可以拒绝预订');
      if (order.status !== 'pending') throw new HttpError(409, '当前订单状态不能拒绝');
      db.prepare("UPDATE orders SET status = 'rejected', updated_at = ? WHERE id = ?").run(now, id);
    } else if (action === 'complete') {
      if (order.status !== 'accepted') throw new HttpError(409, '只有已接受的订单才能完成');
      db.prepare("UPDATE orders SET status = 'completed', updated_at = ? WHERE id = ?").run(now, id);
      db.prepare("UPDATE items SET status = 'sold', updated_at = ? WHERE id = ?").run(now, item.id);
    } else if (action === 'cancel') {
      if (!['pending', 'accepted'].includes(order.status)) {
        throw new HttpError(409, '当前订单状态不能取消');
      }
      if (order.status === 'accepted' && !isBuyer && !isSeller) {
        throw new HttpError(403, '无权取消该订单');
      }
      db.prepare("UPDATE orders SET status = 'cancelled', updated_at = ? WHERE id = ?").run(now, id);
      if (item.status === 'reserved') {
        db.prepare("UPDATE items SET status = 'on_sale', updated_at = ? WHERE id = ?").run(now, item.id);
      }
    } else {
      throw new HttpError(400, '不支持的订单操作');
    }
    res.json({ order: toOrder(getOrder(id), req.user.id) });
  }),
);
