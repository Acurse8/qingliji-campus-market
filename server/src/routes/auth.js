import { Router } from 'express';
import bcrypt from 'bcryptjs';
import { db } from '../db.js';
import { CAMPUSES } from '../constants.js';
import { toUser } from '../serializers.js';
import { HttpError, authRequired, nowIso, requireString, signToken, wrap } from '../utils.js';

export const authRouter = Router();

const AVATAR_COLORS = ['#1f7a5c', '#c97b2f', '#4a6fa5', '#8a5a9e', '#b4533a', '#2f7f8f'];

authRouter.post(
  '/register',
  wrap((req, res) => {
    const body = req.body ?? {};
    const username = requireString(body.username, '用户名', 3, 20);
    if (!/^[a-zA-Z0-9_]+$/.test(username)) {
      throw new HttpError(400, '用户名只能包含字母、数字和下划线');
    }
    const password = requireString(body.password, '密码', 6, 32);
    const nickname = requireString(body.nickname, '昵称', 2, 16);
    const campus = String(body.campus || '呈贡校区').trim();
    if (!CAMPUSES.includes(campus)) throw new HttpError(400, '请选择正确的校区');
    const contact = String(body.contact || '').trim();
    if (contact.length > 40) throw new HttpError(400, '联系方式不能超过 40 个字符');

    const exists = db.prepare('SELECT id FROM users WHERE username = ?').get(username);
    if (exists) throw new HttpError(409, '该用户名已被注册');

    const color = AVATAR_COLORS[username.length % AVATAR_COLORS.length];
    const result = db
      .prepare(
        `INSERT INTO users (username, password_hash, nickname, campus, contact, role, avatar_color, created_at)
         VALUES (?, ?, ?, ?, ?, 'user', ?, ?)`,
      )
      .run(username, bcrypt.hashSync(password, 10), nickname, campus, contact, color, nowIso());
    const user = db.prepare('SELECT * FROM users WHERE id = ?').get(Number(result.lastInsertRowid));
    res.status(201).json({ token: signToken(user), user: toUser(user) });
  }),
);

authRouter.post(
  '/login',
  wrap((req, res) => {
    const body = req.body ?? {};
    const username = String(body.username || '').trim();
    const password = String(body.password || '');
    if (!username || !password) throw new HttpError(400, '请输入用户名和密码');
    const user = db.prepare('SELECT * FROM users WHERE username = ?').get(username);
    if (!user || !bcrypt.compareSync(password, user.password_hash)) {
      throw new HttpError(401, '用户名或密码不正确');
    }
    res.json({ token: signToken(user), user: toUser(user) });
  }),
);

authRouter.get(
  '/me',
  authRequired,
  wrap((req, res) => {
    res.json({ user: toUser(req.user) });
  }),
);

authRouter.put(
  '/me',
  authRequired,
  wrap((req, res) => {
    const body = req.body ?? {};
    const nickname = requireString(body.nickname, '昵称', 2, 16);
    const campus = String(body.campus || '').trim();
    if (!CAMPUSES.includes(campus)) throw new HttpError(400, '请选择正确的校区');
    const contact = String(body.contact || '').trim();
    if (contact.length > 40) throw new HttpError(400, '联系方式不能超过 40 个字符');
    db.prepare('UPDATE users SET nickname = ?, campus = ?, contact = ? WHERE id = ?').run(
      nickname,
      campus,
      contact,
      req.user.id,
    );
    const user = db.prepare('SELECT * FROM users WHERE id = ?').get(req.user.id);
    res.json({ user: toUser(user) });
  }),
);
