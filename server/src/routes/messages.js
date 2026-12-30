import { Router } from 'express';
import { db } from '../db.js';
import { toMessage } from '../serializers.js';
import { HttpError, authRequired, nowIso, toPositiveInt, wrap } from '../utils.js';

export const messagesRouter = Router();

const CONVERSATION_SELECT = `
  SELECT m.*, i.title AS item_title, i.category AS item_category, i.image AS item_image,
         i.status AS item_status, i.price AS item_price,
         u.id AS peer_id, u.nickname AS peer_nickname, u.avatar_color AS peer_color
  FROM messages m
  JOIN items i ON i.id = m.item_id
  JOIN users u ON u.id = CASE WHEN m.sender_id = ? THEN m.receiver_id ELSE m.sender_id END
  WHERE m.sender_id = ? OR m.receiver_id = ?
  ORDER BY m.created_at DESC, m.id DESC
`;

messagesRouter.get(
  '/conversations',
  authRequired,
  wrap((req, res) => {
    const rows = db.prepare(CONVERSATION_SELECT).all(req.user.id, req.user.id, req.user.id);
    const map = new Map();
    for (const row of rows) {
      const key = `${row.item_id}:${row.peer_id}`;
      if (!map.has(key)) {
        map.set(key, {
          itemId: row.item_id,
          peer: { id: row.peer_id, nickname: row.peer_nickname, avatarColor: row.peer_color },
          item: {
            id: row.item_id,
            title: row.item_title,
            category: row.item_category,
            image: row.item_image,
            status: row.item_status,
            price: row.item_price,
          },
          lastMessage: row.content,
          lastFromMe: row.sender_id === req.user.id,
          updatedAt: row.created_at,
          unread: 0,
        });
      }
      if (row.receiver_id === req.user.id && !row.read_at) {
        map.get(key).unread += 1;
      }
    }
    res.json({ conversations: Array.from(map.values()) });
  }),
);

messagesRouter.get(
  '/',
  authRequired,
  wrap((req, res) => {
    const itemId = toPositiveInt(req.query.itemId, 0);
    const peerId = toPositiveInt(req.query.peerId, 0);
    if (!itemId || !peerId) throw new HttpError(400, '缺少会话参数');
    const item = db.prepare('SELECT id, title, category, image, price, status FROM items WHERE id = ?').get(itemId);
    if (!item) throw new HttpError(404, '闲置不存在');
    const peer = db.prepare('SELECT * FROM users WHERE id = ?').get(peerId);
    if (!peer) throw new HttpError(404, '对方用户不存在');
    db.prepare(
      'UPDATE messages SET read_at = ? WHERE item_id = ? AND sender_id = ? AND receiver_id = ? AND read_at IS NULL',
    ).run(nowIso(), itemId, peerId, req.user.id);
    const rows = db
      .prepare(
        `SELECT * FROM messages
         WHERE item_id = ? AND ((sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?))
         ORDER BY created_at ASC, id ASC`,
      )
      .all(itemId, req.user.id, peerId, peerId, req.user.id);
    res.json({
      messages: rows.map(toMessage),
      peer: { id: peer.id, nickname: peer.nickname, avatarColor: peer.avatar_color },
      item: {
        id: item.id,
        title: item.title,
        category: item.category,
        image: item.image,
        price: item.price,
        status: item.status,
      },
    });
  }),
);

messagesRouter.post(
  '/',
  authRequired,
  wrap((req, res) => {
    const body = req.body ?? {};
    const itemId = toPositiveInt(body.itemId, 0);
    const receiverId = toPositiveInt(body.receiverId, 0);
    const content = String(body.content || '').trim();
    if (!itemId || !receiverId) throw new HttpError(400, '缺少会话参数');
    if (!content) throw new HttpError(400, '消息内容不能为空');
    if (content.length > 500) throw new HttpError(400, '消息内容不能超过 500 个字符');
    if (receiverId === req.user.id) throw new HttpError(400, '不能给自己发消息');
    const item = db.prepare('SELECT id FROM items WHERE id = ?').get(itemId);
    if (!item) throw new HttpError(404, '闲置不存在');
    const receiver = db.prepare('SELECT id FROM users WHERE id = ?').get(receiverId);
    if (!receiver) throw new HttpError(404, '对方用户不存在');
    const result = db
      .prepare(
        'INSERT INTO messages (item_id, sender_id, receiver_id, content, read_at, created_at) VALUES (?, ?, ?, ?, NULL, ?)',
      )
      .run(itemId, req.user.id, receiverId, content, nowIso());
    const row = db.prepare('SELECT * FROM messages WHERE id = ?').get(Number(result.lastInsertRowid));
    res.status(201).json({ message: toMessage(row) });
  }),
);
