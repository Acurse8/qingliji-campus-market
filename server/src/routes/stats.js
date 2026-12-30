import { Router } from 'express';
import { db } from '../db.js';
import { CATEGORIES } from '../constants.js';
import { wrap } from '../utils.js';

export function buildStats() {
  const count = (sql) => Number(db.prepare(sql).get().count);
  const categoryRows = db
    .prepare("SELECT category, COUNT(*) AS count FROM items WHERE status = 'on_sale' GROUP BY category")
    .all();
  const categoryCount = new Map(categoryRows.map((row) => [row.category, Number(row.count)]));
  return {
    counts: {
      onSale: count("SELECT COUNT(*) AS count FROM items WHERE status = 'on_sale'"),
      reserved: count("SELECT COUNT(*) AS count FROM items WHERE status = 'reserved'"),
      sold: count("SELECT COUNT(*) AS count FROM items WHERE status = 'sold'"),
      items: count('SELECT COUNT(*) AS count FROM items'),
      users: count('SELECT COUNT(*) AS count FROM users'),
      completedOrders: count("SELECT COUNT(*) AS count FROM orders WHERE status = 'completed'"),
      orders: count('SELECT COUNT(*) AS count FROM orders'),
      messages: count('SELECT COUNT(*) AS count FROM messages'),
    },
    categories: CATEGORIES.map((category) => ({
      ...category,
      count: categoryCount.get(category.key) || 0,
    })),
  };
}

export const statsRouter = Router();

statsRouter.get(
  '/',
  wrap((req, res) => {
    res.json(buildStats());
  }),
);
