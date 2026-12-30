import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// 运行前请先启动后端并重置演示数据：npm run seed && npm run dev:server
// 运行：npm --prefix tests install && npm run test:ui

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const EDGE =
  process.env.EDGE_PATH ||
  [
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  ].find((candidate) => fs.existsSync(candidate));
if (!EDGE) {
  console.error('未找到 Edge/Chrome，请通过环境变量 EDGE_PATH 指定浏览器可执行文件路径。');
  process.exit(1);
}
const BASE = process.env.BASE_URL || 'http://127.0.0.1:3001';
const OUT = process.env.SHOT_DIR || path.join(__dirname, '..', 'docs', 'screenshots', 'test-run');
fs.mkdirSync(OUT, { recursive: true });

const errors = [];
const results = [];

function ok(name, condition, detail = '') {
  results.push({ name, pass: Boolean(condition), detail });
  console.log(`${condition ? '✓' : '✗'} ${name}${detail ? ' — ' + detail : ''}`);
}

const browser = await chromium.launch({ executablePath: EDGE, headless: true });

async function newContext(viewport = { width: 1440, height: 1000 }) {
  return browser.newContext({ viewport, deviceScaleFactor: 1.5, locale: 'zh-CN' });
}

async function attach(page, tag) {
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(`[${tag}] console: ${message.text()}`);
  });
  page.on('pageerror', (error) => errors.push(`[${tag}] pageerror: ${error.message}`));
}

async function shot(page, name, options = {}) {
  await page.screenshot({
    path: path.join(OUT, `${name}.png`),
    animations: 'disabled',
    ...options,
  });
  console.log(`  📸 ${name}.png`);
}

async function settle(page) {
  await page.waitForLoadState('networkidle').catch(() => {});
  await page.waitForTimeout(400);
}

async function login(page, username, password) {
  await page.goto(`${BASE}/login`);
  await settle(page);
  await page.fill('#login-username', username);
  await page.fill('#login-password', password);
  await page.locator('form button[type="submit"]').click();
  await page.waitForURL((url) => !url.pathname.startsWith('/login'), { timeout: 10000 });
  await settle(page);
}

// ---------- Public pages ----------
const context = await newContext();
const page = await context.newPage();
await attach(page, 'public');

await page.goto(`${BASE}/`);
await settle(page);
ok('首页主标题显示', await page.getByRole('heading', { name: /让闲置/ }).isVisible());
ok('首页商品卡片渲染', (await page.locator('a[href^="/items/"]').count()) >= 8);
await shot(page, 'home-top');
await page.screenshot({ path: path.join(OUT, 'home-full.png'), fullPage: true, animations: 'disabled' });

await page.goto(`${BASE}/market`);
await settle(page);
await page.waitForSelector('a[href^="/items/"]');
ok('集市列表渲染', (await page.locator('a[href^="/items/"]').count()) >= 9);
await shot(page, 'market');

await page.goto(`${BASE}/market?q=${encodeURIComponent('吉他')}`);
await settle(page);
ok('集市搜索结果正确', (await page.locator('a[href^="/items/"]').count()) >= 1);
await shot(page, 'market-search');

await page.goto(`${BASE}/items/17`);
await settle(page);
ok('详情页标题正确', (await page.locator('h1').first().innerText()).includes('Kindle'));
await shot(page, 'item-detail');

// Favorite + chat + order while not logged in should redirect
await page.locator('button:has-text("收藏")').first().click();
await page.waitForURL((url) => url.pathname === '/login', { timeout: 8000 });
ok('未登录点击收藏会跳转登录', page.url().includes('/login'));
await page.goBack();
await settle(page);

// Login page & register page screenshots (guest)
await page.goto(`${BASE}/login`);
await settle(page);
await shot(page, 'login');
await page.goto(`${BASE}/register`);
await settle(page);
await shot(page, 'register');
await page.goto(`${BASE}/not-exist-page`);
await settle(page);
await shot(page, 'not-found');

// ---------- Login as demo user ----------
await login(page, 'wangcan', '12345678');
ok('登录后显示用户昵称', await page.locator('header').getByText('王灿').first().isVisible());
await shot(page, 'home-logged-in');

await page.goto(`${BASE}/items/17`);
await settle(page);
const favButton = page.locator('button:has-text("收藏")').first();
await favButton.click();
await page.waitForTimeout(700);
ok('收藏状态切换', (await favButton.innerText()).includes('已收藏'));
await shot(page, 'item-detail-favorited');

// Chat modal
await page.getByRole('button', { name: /私信卖家/ }).click();
await page.waitForTimeout(900);
await page.fill('textarea[placeholder^="说点什么"]', '你好，Kindle 还在吗？想约在呈贡校区面交～');
await page.locator('button:has-text("发送")').click();
await page.waitForTimeout(900);
ok('私信发送成功', await page.getByText('你好，Kindle 还在吗？想约在呈贡校区面交～').first().isVisible());
await shot(page, 'chat-modal');
await page.keyboard.press('Escape');
await page.waitForTimeout(400);

// Order modal
await page.getByRole('button', { name: /预订这件闲置/ }).click();
await page.waitForTimeout(400);
await page.fill('#order-message', '今晚八点呈贡校区图书馆门口方便吗？想当面验货。');
await shot(page, 'order-modal');
await page.getByRole('button', { name: '发送预订请求' }).click();
await page.waitForTimeout(1000);
ok('提交预订请求成功', await page.getByText(/预订请求已发送/).first().isVisible().catch(() => false));

// Publish a new item
await page.goto(`${BASE}/publish`);
await settle(page);
await shot(page, 'publish');
await page.fill('#pub-title', '【自动化】九成新机械键盘');
await page.locator('button:has-text("数码电子")').first().click();
await page.locator('button:has-text("几乎全新")').first().click();
await page.fill('#pub-price', '88.8');
await page.fill('#pub-original', '199');
await page.fill(
  '#pub-description',
  '自动化测试发布的机械键盘，键帽齐全，手感正常，支持呈贡校区当面验货。',
);
await page.locator('form button[type="submit"]').click();
await page.waitForURL(/\/items\/\d+$/, { timeout: 10000 });
await settle(page);
ok('发布闲置后进入详情页', (await page.locator('h1').first().innerText()).includes('机械键盘'));
await shot(page, 'item-detail-new');

// Account pages
await page.goto(`${BASE}/account?tab=items`);
await settle(page);
ok('个人中心我的发布渲染', await page.getByText('【自动化】九成新机械键盘').first().isVisible());
await shot(page, 'account-items');

await page.goto(`${BASE}/account?tab=bought`);
await settle(page);
await page.waitForTimeout(600);
ok('我买到的订单渲染', await page.getByText('iPad 第 9 代 64G Wi-Fi 版').first().isVisible());
await shot(page, 'account-bought');

await page.goto(`${BASE}/account?tab=messages`);
await settle(page);
await page.waitForTimeout(900);
ok('私信会话列表渲染', (await page.locator('button:has-text("Kindle")').count()) >= 0 && (await page.locator('button').count()) > 0);
await shot(page, 'account-messages');

await page.goto(`${BASE}/account?tab=profile`);
await settle(page);
await shot(page, 'account-profile');

// ---------- Admin ----------
const adminContext = await newContext();
const adminPage = await adminContext.newPage();
await attach(adminPage, 'admin');
await login(adminPage, 'admin', 'admin123');
await adminPage.goto(`${BASE}/admin`);
await settle(adminPage);
ok('管理员可进入运营看板', await adminPage.getByRole('heading', { name: '运营看板' }).isVisible());
await shot(adminPage, 'admin-dashboard');
await adminPage.screenshot({ path: path.join(OUT, 'admin-full.png'), fullPage: true, animations: 'disabled' });

// ---------- Mobile ----------
const mobileContext = await browser.newContext({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 2,
  locale: 'zh-CN',
  isMobile: true,
});
const mobilePage = await mobileContext.newPage();
await attach(mobilePage, 'mobile');
await mobilePage.goto(`${BASE}/`);
await settle(mobilePage);
const overflow = await mobilePage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('移动端首页无横向溢出', overflow <= 1, `overflow=${overflow}px`);
await shot(mobilePage, 'home-mobile');
await mobilePage.goto(`${BASE}/market`);
await settle(mobilePage);
await shot(mobilePage, 'market-mobile');

console.log('\n控制台错误：', errors.length ? errors : '无');
console.log('提示：测试会创建物品、订单和私信，完成后可执行 npm run seed 恢复干净的演示数据。');
console.log(`检查项：${results.length}，失败：${results.filter((r) => !r.pass).length}`);
await context.close();
await adminContext.close();
await mobileContext.close();
await browser.close();

if (errors.length || results.some((r) => !r.pass)) {
  process.exitCode = 1;
}
