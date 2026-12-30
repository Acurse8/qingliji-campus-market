import jwt from 'jsonwebtoken';
import { db } from './db.js';

export const JWT_SECRET =
  process.env.JWT_SECRET || 'qingliji-dev-secret-change-me-in-production';
const TOKEN_TTL = '7d';

export class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.name = 'HttpError';
    this.status = status;
  }
}

export const wrap = (fn) => (req, res, next) => {
  try {
    const result = fn(req, res, next);
    if (result && typeof result.catch === 'function') result.catch(next);
  } catch (error) {
    next(error);
  }
};

export function nowIso() {
  return new Date().toISOString();
}

export function signToken(user) {
  return jwt.sign({ sub: String(user.id), role: user.role }, JWT_SECRET, {
    expiresIn: TOKEN_TTL,
  });
}

function readToken(req) {
  const header = req.headers.authorization || '';
  if (!header.startsWith('Bearer ')) return null;
  return header.slice(7).trim();
}

function resolveUser(req) {
  const token = readToken(req);
  if (!token) return null;
  try {
    const payload = jwt.verify(token, JWT_SECRET);
    const user = db.prepare('SELECT * FROM users WHERE id = ?').get(Number(payload.sub));
    return user || null;
  } catch {
    return null;
  }
}

export function authRequired(req, res, next) {
  const user = resolveUser(req);
  if (!user) return next(new HttpError(401, '请先登录后再操作'));
  req.user = user;
  return next();
}

export function authOptional(req, res, next) {
  req.user = resolveUser(req);
  return next();
}

export function adminRequired(req, res, next) {
  const user = resolveUser(req);
  if (!user) return next(new HttpError(401, '请先登录后再操作'));
  if (user.role !== 'admin') return next(new HttpError(403, '该操作仅管理员可用'));
  req.user = user;
  return next();
}

export function toPositiveInt(value, fallback) {
  const n = Number.parseInt(value, 10);
  return Number.isFinite(n) && n > 0 ? n : fallback;
}

export function requireString(value, field, min = 1, max = 200) {
  if (typeof value !== 'string') throw new HttpError(400, `${field}不能为空`);
  const text = value.trim();
  if (text.length < min) throw new HttpError(400, `${field}至少需要 ${min} 个字符`);
  if (text.length > max) throw new HttpError(400, `${field}不能超过 ${max} 个字符`);
  return text;
}
