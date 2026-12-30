import { Router } from 'express';
import { db } from '../db.js';
import { toItem } from '../serializers.js';
import { authRequired, wrap } from '../utils.js';

export const favoritesRouter = Router();

favoritesRouter.get(
  '/',
  authRequired,
  wrap((req, res) => {
    const rows = db
      .prepare(
        `SELECT i.*, u.nickname AS seller_nickname, u.avatar_color AS seller_color,
                u.campus AS seller_campus, u.contact AS seller_contact,
                (SELECT COUNT(*) FROM favorites f2 WHERE f2.item_id = i.id) AS fav_count,
                (SELECT COUNT(*) FROM orders o WHERE o.item_id = i.id AND o.status IN ('pending', 'accepted')) AS active_order_count
         FROM favorites f
         JOIN items i ON i.id = f.item_id
         JOIN users u ON u.id = i.seller_id
         WHERE f.user_id = ?
         ORDER BY f.created_at DESC, i.id DESC`,
      )
      .all(req.user.id);
    res.json({ items: rows.map(toItem) });
  }),
);
