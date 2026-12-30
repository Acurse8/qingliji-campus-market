# 青鲤集 · 校园闲置物品交易平台

《Web 技术及应用开发》期末大作业  
云南大学软件学院 · 网络空间安全 · 王灿（20241120156）

**GitHub 仓库：** <https://github.com/Acurse8/qingliji-campus-market>

一个面向校园的二手闲置交易平台：用 Vue 3 + Tailwind CSS 构建单页前端，用 Node.js + Express + SQLite 提供 RESTful API，覆盖「发布—发现—沟通—成交—管理」的完整闭环。

![首页](docs/screenshots/home-top.png)

## 项目亮点

- **完整业务闭环**：注册 / 登录、发布与编辑闲置、搜索筛选排序、收藏、预订、订单状态流转、私信、个人中心和管理端看板。
- **现代前端技术**：Vue 3 组合式 API、Vite、Tailwind CSS 4、Pinia、Vue Router；9 个页面、18 个组件，路由按页面懒加载。
- **MVVM + 组件化**：视图只负责展示与收集输入，状态与网络请求分别收敛到 Pinia / composables / api 模块；通过 props 与 events 通信。
- **服务端兜底**：JWT 认证、bcryptjs 密码哈希、角色与资源归属校验、参数白名单、统一错误响应；订单与物品状态机由服务端统一校验。
- **界面与响应式**：米白 + 墨绿 + 琥珀的校园视觉，圆润的青鲤 Logo，Tailwind `@theme` 设计变量；支持手机端浏览（390px 宽度无横向溢出）。
- **可验证**：30 项接口冒烟断言 + 16 项 Playwright 界面检查，附完整报告与截图。
- **零原生数据库依赖**：使用 Node.js 内置 `node:sqlite`，Windows 下无需编译 `better-sqlite3` 等原生模块。

| 首页 | 运营看板 |
| --- | --- |
| ![首页](docs/screenshots/home-top.png) | ![运营看板](docs/screenshots/admin-dashboard.png) |

## 技术栈

| 层次 | 技术 | 版本 |
| --- | --- | --- |
| 前端框架 | Vue | 3.5.48 |
| 构建工具 | Vite | 8.4.6 |
| CSS 框架 | Tailwind CSS | 4.3.5 |
| 状态管理 | Pinia | 4.1.1 |
| 路由 | Vue Router | 5.7.7 |
| 服务端 | Node.js / Express | 24.21.0 / 5.3.0 |
| 数据库 | SQLite（`node:sqlite`） | Node.js 内置 |
| 认证 | jsonwebtoken / bcryptjs | 9.0.3 / 3.0.3 |
| 界面测试 | Playwright-core | 1.66.1 |

## 目录结构

```text
qingliji-campus-market/
├─ server/                         # Node.js + Express 后端
│  ├─ src/
│  │  ├─ index.js                  # 入口：中间件、路由、静态托管、错误处理
│  │  ├─ db.js                     # SQLite 连接与建表
│  │  ├─ seed.js                   # 种子数据（5 用户、17 件闲置等）
│  │  ├─ utils.js                  # JWT、鉴权、HttpError、参数校验
│  │  ├─ serializers.js            # snake_case → camelCase
│  │  └─ routes/                   # auth / items / favorites / orders / messages / stats / admin
│  ├─ scripts/smoke-test.mjs       # 30 项接口测试
│  ├─ .env.example
│  └─ data/                        # 运行后生成的 SQLite 文件（已忽略）
├─ web/                            # Vue 3 单页前端
│  ├─ src/
│  │  ├─ main.js / App.vue
│  │  ├─ router/                   # 路由与守卫
│  │  ├─ stores/auth.js            # Pinia 登录态
│  │  ├─ api/http.js               # fetch 封装、Token、401 事件
│  │  ├─ views/                    # 9 个页面
│  │  ├─ components/               # 18 个组件（含 account/ 子面板）
│  │  ├─ composables/toast.js
│  │  ├─ utils/format.js
│  │  ├─ constants.js
│  │  └─ assets/main.css           # Tailwind 主题与组件类
│  └─ public/favicon.svg
├─ tests/                          # Playwright 界面测试（单独依赖）
│  ├─ ui-smoke.mjs
│  └─ package.json
├─ docs/                           # 报告、截图、配图与生成脚本
│  ├─ 24_王灿_20241120156_Web技术及应用开发期末大作业报告.docx
│  ├─ 24_王灿_20241120156_Web技术及应用开发期末大作业报告.pdf   # 预览版
│  ├─ screenshots/
│  ├─ diagrams/
│  ├─ build_report.py              # 生成 Word 报告
│  └─ make_toc.py                  # 从 PDF 回读标题页码，生成静态目录
├─ package.json                    # 根脚本
└─ README.md
```

## 快速开始

环境要求：**Node.js 24 或更高（实测 24.21.0）**，Windows / macOS / Linux 均可；现代浏览器（Edge / Chrome / Firefox / Safari）。项目使用 Node.js 内置的 `node:sqlite`，更早的 Node 版本可能需要额外的实验参数，建议直接使用 Node 24。项目默认使用 3001 与 5173 端口。

```bash
# 1. 安装前后端依赖
npm run install:all
# 也可以使用 pnpm：pnpm --dir server install && pnpm --dir web install

# 2. 重置演示数据（首次运行也会自动建表与写入种子数据）
npm run seed

# 3. 开发模式（两个终端分别执行）
npm run dev:server     # http://localhost:3001
npm run dev:web        # http://localhost:5173（/api 代理到 3001）

# 4. 生产模式（构建前端后由 Express 一体化托管）
npm run build
npm start              # http://localhost:3001
```

> Windows 上如果没有全局 `npm`，可使用随 Node 附带的 npm，或按现有环境改用 pnpm。
> 生产部署时可通过 `server/.env` 配置 `PORT` 与 `JWT_SECRET`，示例见 `server/.env.example`。数据库文件位于 `server/data/qingliji.db`，执行 `npm run seed` 可清空并重建演示数据。

## 演示账号

| 用户名 | 密码 | 说明 |
| --- | --- | --- |
| `wangcan` | `12345678` | 普通用户；有发布、收藏、订单和私信数据，适合体验主流程 |
| `linxi` | `12345678` | 普通用户；种子数据中的卖家与买家 |
| `zhouyu` | `12345678` | 普通用户；种子数据中的卖家 |
| `susu` | `12345678` | 普通用户；种子数据中的卖家 |
| `admin` | `admin123` | 管理员；可进入 `/admin` 运营看板并上下架商品 |

所有演示信息均为虚构，不包含真实个人信息。

## 主要功能

| 模块 | 功能 |
| --- | --- |
| 用户与认证 | 注册、登录、退出、个人资料、普通用户 / 管理员角色 |
| 闲置管理 | 发布、编辑、删除、上架、下架、分类、成色、校区筛选、关键词搜索、排序、分页、同类推荐 |
| 交易与沟通 | 收藏 / 取消收藏、发起预订、卖家接受 / 拒绝、完成 / 取消、物品状态联动、围绕物品的私信会话 |
| 个人中心 | 我的发布、我买到的、我卖出的、我的收藏、私信消息、个人资料 |
| 运营管理 | 在售 / 已售 / 用户 / 完成订单统计、分类分布、订单状态分布、最近发布、最近用户、商品上下架 |
| 公共数据 | 首页在售数量、用户数、完成订单数与分类在售数量 |

订单与物品状态联动：

```text
下单 pending（on_sale）
  ├─ 卖家接受 → accepted（reserved）
  │    ├─ 买家/卖家确认完成 → completed（sold）
  │    └─ 取消 → cancelled（恢复 on_sale）
  ├─ 卖家拒绝 → rejected（保持 on_sale）
  └─ 买家取消 → cancelled（保持 on_sale）
```

## API 概览

统一前缀 `/api`，成功返回资源对象或分页对象，失败返回 `{ "message": "..." }` 并配合 HTTP 状态码。认证使用 `Authorization: Bearer <token>`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/auth/register` / `/auth/login` | 注册 / 登录 |
| GET / PUT | `/auth/me` | 当前用户 / 修改资料 |
| GET | `/items` | 分页、搜索、筛选、排序（公开） |
| GET / POST | `/items`、`/items/mine`、`/items/:id` | 详情、我的发布、发布 |
| PUT / DELETE | `/items/:id` | 编辑 / 删除 |
| PATCH | `/items/:id/status` | 上架 / 下架 |
| POST | `/items/:id/favorite` | 收藏 / 取消收藏 |
| GET | `/favorites` | 收藏列表 |
| GET / POST | `/orders` | 我的订单 / 发起预订 |
| PATCH | `/orders/:id` | 接受 / 拒绝 / 完成 / 取消 |
| GET | `/messages/conversations`、`/messages` | 会话列表 / 聊天记录 |
| POST | `/messages` | 发送私信 |
| GET | `/stats` | 首页统计（公开） |
| GET | `/admin/overview`、`/admin/users` | 运营看板 / 用户列表（管理员） |
| PATCH | `/admin/items/:id/status` | 管理端上下架（管理员） |
| GET | `/health` | 健康检查 |

完整 24 个接口的说明、状态码、权限划分与关键实现见 `docs/` 中的报告第 3 章。

## 测试

### 接口冒烟测试（30 项）

先启动后端，再运行：

```bash
npm run dev:server
# 另一个终端
npm run test:api
# 或直接：node server/scripts/smoke-test.mjs
```

测试覆盖公共接口、认证权限、闲置 CRUD、收藏、订单流转、私信和管理端。测试会写入测试数据，结束后执行 `npm run seed` 恢复演示数据。

### 界面测试（16 项）

界面测试与生产依赖分离，需要单独安装：

```bash
npm run install:tests
# 确保后端已启动并已 seed
npm run test:ui
```

默认查找 Windows 上的 Edge / Chrome 可执行文件，可通过环境变量 `EDGE_PATH` 指定浏览器路径；截图默认保存在 `docs/screenshots/test-run/`（已忽略）。测试驱动浏览器检查首页、集市、详情、未登录跳转、登录、收藏、私信、预订、发布、个人中心、管理端以及移动端 390px 布局，并监听 console error 与 pageerror。测试结束后执行 `npm run seed` 恢复数据。

## 报告与提交

- 课程报告（Word）：[24_王灿_20241120156_Web技术及应用开发期末大作业报告.docx](docs/24_王灿_20241120156_Web技术及应用开发期末大作业报告.docx)
- 报告 PDF 预览：[24_王灿_20241120156_Web技术及应用开发期末大作业报告.pdf](docs/24_王灿_20241120156_Web技术及应用开发期末大作业报告.pdf)
- 报告包含统一封面、成绩考核表（自评分 90）、目录、需求规格说明、系统架构设计、API 设计与实现、前端详细设计、项目实现、个人工作说明与总结、参考文献。
- 报告由 `docs/build_report.py` 使用 `python-docx` 生成，`docs/make_toc.py` 从 PDF 回读标题页码生成静态目录；重建方式：
  ```bash
  python docs/build_report.py
  # 如需重新计算目录页码：先导出 PDF，再执行 make_toc.py 并重建
  ```
- 代码备份压缩包用于提交到老师指定网盘；GitHub 仓库中的源码、README、报告、截图与配图保持一致。

## 开发说明

- 前端开发服务器通过 Vite 的 `server.proxy` 把 `/api` 转发到 3001，不需要额外配置跨域。
- 用户上传图片仅支持外链地址；未填写或加载失败时，前端自动使用分类插画封面。
- 登录态保存在 `localStorage`，接口返回 401 时触发 `qingliji:unauthorized` 事件，由 `App.vue` 统一退出并提示。
- 尚未实现：文件上传、WebSocket 实时私信、在线支付、实名认证、刷新令牌、审核日志、密码找回等；这些在报告第 5.5 节作为后续改进方向列出。
- 开发过程中使用 AI 编程助手辅助代码初稿与错误排查，具体说明见报告第 6.1 节。

## 许可

本项目为云南大学《Web 技术及应用开发》课程期末大作业，仅用于课程学习与展示。引用或复用前请先阅读报告中的工作说明与参考文献。
