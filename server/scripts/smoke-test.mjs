/**
 * 青鲤集 API 冒烟测试
 * 运行前先启动后端：cd server && npm run dev
 * 运行：node scripts/smoke-test.mjs
 * 注意：脚本会创建并操作测试数据，运行后可执行 `npm run seed` 重置演示数据。
 */
import assert from 'node:assert/strict';

const BASE = process.env.API_BASE || 'http://localhost:3001/api';

async function api(path, { method = 'GET', token, body } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  const response = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await response.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }
  return { status: response.status, data };
}

const checks = [];
function check(name, condition, detail = '') {
  checks.push({ name, pass: Boolean(condition), detail });
  if (!condition) console.error(`  ✗ ${name} ${detail}`);
  else console.log(`  ✓ ${name}`);
}

async function login(username, password) {
  const res = await api('/auth/login', { method: 'POST', body: { username, password } });
  assert.equal(res.status, 200, `登录失败：${username}`);
  return res.data.token;
}

console.log(`[1/7] 公共接口  ${BASE}`);
const health = await api('/health');
check('健康检查返回 ok', health.status === 200 && health.data.status === 'ok');
const stats = await api('/stats');
check('统计接口返回分类与计数', stats.status === 200 && stats.data.categories.length === 7 && stats.data.counts.users >= 5);
const list = await api('/items?pageSize=4');
check('物品列表分页正常', list.status === 200 && list.data.items.length === 4 && list.data.total >= 10);
const search = await api('/items?q=' + encodeURIComponent('吉他'));
check('关键词搜索命中', search.status === 200 && search.data.items.some((i) => i.title.includes('吉他')));
const sorted = await api('/items?sort=price_asc&pageSize=3');
check('价格升序排序正确', sorted.data.items[0].price <= sorted.data.items[1].price);
const cats = await api('/items?category=books');
check('分类筛选生效', cats.data.items.every((i) => i.category === 'books'));

console.log('[2/7] 认证与权限');
const wang = await login('wangcan', '12345678');
const lin = await login('linxi', '12345678');
const admin = await login('admin', 'admin123');
const me = await api('/auth/me', { token: wang });
const linMe = await api('/auth/me', { token: lin });
check('登录后可获取当前用户', me.status === 200 && me.data.user.username === 'wangcan');
const noAuth = await api('/orders');
check('未登录访问订单返回 401', noAuth.status === 401);
const badLogin = await api('/auth/login', { method: 'POST', body: { username: 'wangcan', password: 'wrong' } });
check('错误密码返回 401', badLogin.status === 401);

console.log('[3/7] 发布 / 编辑 / 删除物品');
const created = await api('/items', {
  method: 'POST',
  token: wang,
  body: {
    title: '冒烟测试 · 二手计算器',
    description: '这是一条自动化冒烟测试创建的物品描述，运行结束后会被删除。',
    price: 19.9,
    originalPrice: 49,
    category: 'other',
    condition: 'good',
    campus: '呈贡校区',
  },
});
check('登录用户可发布物品', created.status === 201 && created.data.item.title === '冒烟测试 · 二手计算器');
const itemId = created.data.item.id;
const forbidden = await api(`/items/${itemId}`, {
  method: 'PUT',
  token: lin,
  body: { title: '越权修改', description: '这条描述不应该写入成功，越权应当被拦截。', price: 1, category: 'other', condition: 'good', campus: '呈贡校区' },
});
check('非本人编辑返回 403', forbidden.status === 403);
const updated = await api(`/items/${itemId}`, {
  method: 'PUT',
  token: wang,
  body: { title: '冒烟测试 · 二手计算器（已改）', description: '编辑后的描述，仍然用于冒烟测试验证。', price: 15, category: 'other', condition: 'good', campus: '呈贡校区' },
});
check('本人可编辑物品', updated.status === 200 && updated.data.item.price === 15);
const detail = await api(`/items/${itemId}`);
check('详情页可读取', detail.status === 200 && detail.data.item.id === itemId && detail.data.seller.nickname === '王灿');

console.log('[4/7] 收藏');
const fav1 = await api(`/items/${itemId}/favorite`, { method: 'POST', token: lin });
check('收藏成功', fav1.status === 200 && fav1.data.favorited === true && fav1.data.count === 1);
const favs = await api('/favorites', { token: lin });
check('收藏列表包含该物品', favs.data.items.some((i) => i.id === itemId));
const fav2 = await api(`/items/${itemId}/favorite`, { method: 'POST', token: lin });
check('再次点击取消收藏', fav2.status === 200 && fav2.data.favorited === false);

console.log('[5/7] 订单流转');
const order = await api('/orders', { method: 'POST', token: lin, body: { itemId, message: '冒烟测试下单留言' } });
check('买家可发起预订', order.status === 201 && order.data.order.status === 'pending');
const orderId = order.data.order.id;
const selfOrder = await api('/orders', { method: 'POST', token: wang, body: { itemId, message: '自己买自己' } });
check('卖家不能预订自己的物品', selfOrder.status === 400 || selfOrder.status === 409);
const accept = await api(`/orders/${orderId}`, { method: 'PATCH', token: wang, body: { action: 'accept' } });
check('卖家接受预订', accept.status === 200 && accept.data.order.status === 'accepted');
const reserved = await api(`/items/${itemId}`);
check('物品状态变为已预订', reserved.data.item.status === 'reserved');
const complete = await api(`/orders/${orderId}`, { method: 'PATCH', token: lin, body: { action: 'complete' } });
check('买家确认完成交易', complete.status === 200 && complete.data.order.status === 'completed');
const sold = await api(`/items/${itemId}`);
check('物品状态变为已售出', sold.data.item.status === 'sold');
const orders = await api('/orders', { token: lin });
check('订单列表包含已完成订单', orders.data.orders.some((o) => o.id === orderId && o.role === 'buyer'));

console.log('[6/7] 私信沟通');
const sent = await api('/messages', { method: 'POST', token: lin, body: { itemId, receiverId: detail.data.seller.id, content: '冒烟测试：你好，还在吗？' } });
check('可发送私信', sent.status === 201 && sent.data.message.content.includes('冒烟测试'));
const conversations = await api('/messages/conversations', { token: wang });
check('会话列表包含该会话', conversations.data.conversations.some((c) => c.itemId === itemId));
const thread = await api(`/messages?itemId=${itemId}&peerId=${linMe.data.user.id}`, { token: wang });
check('可读取会话消息', thread.status === 200 && thread.data.messages.length >= 1);

console.log('[7/7] 管理端与清理');
const overview = await api('/admin/overview', { token: admin });
check('管理员可读取总览', overview.status === 200 && overview.data.counts.items >= 1 && overview.data.recentItems.length > 0);
const adminDenied = await api('/admin/overview', { token: wang });
check('普通用户访问管理端返回 403', adminDenied.status === 403);
const adminUsers = await api('/admin/users', { token: admin });
check('管理员可读取用户列表', adminUsers.status === 200 && adminUsers.data.users.length >= 5);
const delSold = await api(`/items/${itemId}`, { method: 'DELETE', token: wang });
check('已有订单的物品禁止删除', delSold.status === 409);

const failed = checks.filter((c) => !c.pass);
console.log(`\n共 ${checks.length} 项检查，通过 ${checks.length - failed.length} 项，失败 ${failed.length} 项。`);
if (failed.length) {
  console.error('失败项：', failed);
  process.exit(1);
}
console.log('冒烟测试全部通过。运行 `npm run seed` 可恢复干净的演示数据。');
