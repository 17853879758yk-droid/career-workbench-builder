---
name: career-workbench-builder
description: '求职工作台搭建 Skill（飞书表格驱动）：教你把飞书多维表格里的秋招投递 / 日程，搭成本地可运行的个人求职仪表盘（投递看板 / 日程日历 / 岗位库 / 简历库 / 岗位决策双模式），并附一套飞书求职管理 Agent 的搭建指令。所有操作仅限你自己的飞书表格与本地文件，不涉及小红书账号，不发布 / 回复任何小红书内容。解决求职信息散落、凭感觉投递、难做理性跟进的问题。'
agent_created: true
---

# Career Workbench Builder（求职工作台搭建器 · 飞书表格驱动）

> **权限与数据说明（安装前必读）**
> - 本 Skill **仅操作你本人提供的飞书多维表格**，**不接触小红书账号，不发布 / 回复 / 采集任何小红书内容**。
> - 运行需要：① 在你自己电脑本地安装 Python 跑 Flask 仪表盘（仅本地运行，不外连公网）；② 你的飞书 Base 链接与 `app_password`（由你提供，仅存本地配置 / 环境变量，绝不上传、不写前端）；③ 可选的 JD 分析 API Key（由你提供，仅存本地）。
> - 会读写的本地文件：`cache.json`（飞书数据缓存）、简历母版与个人档案（仅留本机，不上传）。

> **最高原则（不可动摇）**：这个工作台的核心数据**永远来自飞书多维表格**，不是本地 JSON。
> 任何被生成的脚手架，其岗位 / 投递 / 日程数据都必须从飞书读取、可选写回飞书；
> 只有「个人档案」和「简历母版 PDF」默认留在本机（隐私底线）。
> 如果你生成的骨架默认用本地 JSON 假装是数据源，那就是错的、不可用的——这是我们踩过的最大坑。

本 Skill 帮用户把飞书里的秋招数据，变成一个**好看、可交互、本地运行**的个人仪表盘，
同时沉淀一套**飞书求职信息搜集 / 管理 Agent** 的指令（即 `references/agent-prompt.md`），
让 AI 能直接按规则读写飞书表、做岗位归类与跟进提醒。

---

## 0. 什么时候用这个 Skill

- 用户说「做一个求职工作台 / 秋招驾驶舱 / 复刻你的工作台 / 把我飞书里的求职信息做成网页」。
- 用户已有（或准备建）一个飞书多维表格管理投递，想联动一个本地仪表盘。
- 用户想把自己「飞书求职信息管理 Agent」的方法论固化成可复用 prompt。

---

## 1. 五个阶段工作流（Phase 0 → 5）

### Phase 0 — 个性化追问（必须做，且飞书是核心）
用 AskUserQuestion 收集以下，**逐项记录为占位符**，

1. **飞书数据源（核心，不可省略）**
   - 飞书多维表格 Base 链接 / app_password（或 lark-cli 配置方式）。
   - 用户是否已有「秋招投递记录」「事件日程表」等表；表结构参照 `references/table-schema.md`。
   - 如果用户没有，先引导按 `references/table-schema.md` 建表，再继续。
   - 记录为 `{{FEISHU_BASE}}` `{{FEISHU_APP_PASSWORD}}`。

2. **视觉主题 / 风格** —— 简约浅色 / 暗色仪表盘 / 柔和卡片风 / 自定义。
   记录为 `{{THEME}}` `{{THEME_NOTES}}`。

3. **岗位分析的 AI 模型** —— GPT / Claude / 豆包 / Kimi / 用户自己决定。
   只影响 prompt 措辞与按钮文案，不影响工作台本身。记录为 `{{AI_MODEL}}`。

4. **JD 分析模式** —— 复制 Prompt（默认零配置）/ 调 API（可选）/ 两者都要（推荐）。
   记录为 `{{JD_MODE}}`。详见 `references/module-recipes.md` 的 jdecide 段。

5. **已有材料** —— 求职清单 md / 飞书表 app_password / 简历 PDF / 无。记录为 `{{MATERIALS}}`。

6. **要哪些模块（套餐 + 增减）**
   - 极简：个人档案 + 简历库 + 投递看板
   - 标准：+ 岗位库 + 岗位决策
   - 全功能：+ 日程日历 + 首页
   记录为 `{{MODULES}}` `{{PRESET_CHOICE}}`。

> 飞书 base / app_password 是**必问项**，不是可选项。遗漏它就等于忘了整个工作台的地基。

### Phase 1 — 脚手架（飞书优先）
- 后端 `app.py`（Flask，`static_folder=None`）：只做三件事——
  (a) 静态文件服务；(b) `/api/sync` 拉飞书两表写入本地 `cache.json`；(c) `/api/jobs/<id>/stage` 写回飞书。
- 前端 `index.html`：单文件 SPA（内联 CSS/JS，零外部依赖），nav → `<section>` 切换。
- 共享主题 `theme-*.css`：`:root` 变量抽出来，运行时 `@import`。
- **默认数据来自飞书**；`cache.json` 只是本地缓存 / 离线降级，**不是真相源**。
- 模板见 `assets/`（`app_skeleton.py` / `index_skeleton.html` / `theme.css`），其中 app_skeleton 的 sync 段是占位，需按 `references/feishu-setup.md` 接真实 lark 调用。

### Phase 2 — 按所选模块构建
依据 `{{MODULES}}` 从 `references/module-recipes.md` 取配方逐一落地：
首页 / 日程日历 / 投递看板 / 岗位库 / 个人档案（本地）/ 简历库（本地）/ 岗位决策（飞书数据 + 两种分析模式）。
所有岗位 / 日程类数据都走飞书；个人档案、简历母版只留本机。

### Phase 3 — 强制避坑（必须读 `references/pitfalls.md`）
**第一条就是元教训**：数据源认知——工作台核心是飞书表，骨架绝不能是纯本地 JSON。
其余：API 密钥不进 git、JSON 容错解析、Windows 命令行引号、端口占用、无头截图 403、
布局重叠、折叠开关文案 bug、ZIP Slip 等。

### Phase 4 — 运行验证
- 启动 Flask（`port=5173`），确认 `/api/sync` 能拉到飞书数据、`cache.json` 生成。
- 前端：看板渲染、岗位库筛选、岗位决策录入→分析→看板→学习清单全链路。
- 用无头浏览器（Edge `--headless=new --remote-allow-origins=*` + CDP）截图核对布局，0 报错。

### Phase 5 — 产出可移植文档
生成 `build-manual.md`（模板 `references/build-manual.template.md`，所有 `{{...}}` 替换为用户答案），
让朋友即使不用 WorkBuddy，也能把这套方法论粘到 GPT / Claude / 豆包 复刻。
**文档里也必须写明：飞书是唯一数据源，本地 JSON 仅为缓存。**

---

## 2. 占位符协议（贯穿 Skill 与文档）

`{{USER_NAME}}` `{{THEME}}` `{{THEME_NOTES}}` `{{AI_MODEL}}` `{{JD_MODE}}`
`{{MATERIALS}}` `{{MODULES}}` `{{PRESET_CHOICE}}` `{{FEISHU_BASE}}` `{{FEISHU_APP_PASSWORD}}`
`{{ACCENT_*}}`。

Phase 0 未解析，Phase 1 替换为用户答案，可移植文档里保留为填空项留给下一个人。

---

## 3. 关键参考文档（`references/`）

| 文件 | 作用 |
|---|---|
| `retrospective.md` | **最重要**：从飞书设定到工作台落地的完整复盘（功能演进 / 核心功能 / 踩坑经验 / 用户纠错 / 保留与舍弃 / 关键决策）。新会话先读它。 |
| `feishu-setup.md` | 飞书 Base、表 ID、同步 / 写回、`app_password` / lark-cli、隐私边界、降级方案。 |
| `table-schema.md` | 5 张表的字段、优先级枚举（小写 p0/p1/p2/待确认）、岗位方向判定表。 |
| `agent-prompt.md` | 飞书求职信息搜集 / 管理 Agent 的完整 operative prompt（目标 / 铁律 / 方向判定 / 录入 / 链接降级 / 内推 / 拆分 / 状态下一步 / 输出格式）。 |
| `module-recipes.md` | 各模块的构建配方（含岗位决策 6 个 bug 修复 + 两种分析模式 + 飞书同步）。 |
| `pitfalls.md` | 全部避坑清单（环境 / 前端 / 数据·安全）+ 替代方案 + 制作建议。含「遗忘飞书」元教训。 |
| `architecture.md` | 文件树、JSON schema、路由表（飞书为数据源）。 |
| `build-manual.template.md` | 可移植文档模板。 |

> 飞书求职信息搜集 prompt 的**通用版 v2 模板原文**（作者飞书文档
> `https://mcnub3467mno.feishu.cn/docx/XDNGdCLe9o1E6FxS6QMcP5EXn6b`）已**完整并入**
> `references/agent-prompt.md`，并在文末附 kk 实例增强（方向判定 / 铁律 / 录入规则）。
> 该文档顶部写明了 Skill 使用顺序：**先建飞书表 + 配 Agent，再建本地工作台**。

---

## 4. 资源（`assets/`）

- `app_skeleton.py` —— 可运行 Flask 后端骨架（**sync 段为飞书占位**，按 feishu-setup 接真实调用）。
- `index_skeleton.html` —— 完整 SPA 外壳（岗位决策全套 bug 已修复；含 API 模式开关）。
- `theme.css` —— 共享主题（中性浅色仪表盘风，可按 `{{THEME}}` 换皮）。

---

## 5. 给构建者的红线

1. **飞书是唯一真相源**：岗位 / 投递 / 日程一律读飞书写飞书；本地 `cache.json` 只是缓存。
2. **隐私**：个人档案、简历 PDF 只存本机，绝不写飞书 / 上公网；`app_password` 不进 git、不进分享文档。
3. **不编造**：公司、截止时间、链接只来自飞书 / 官网核对；不足标「待补查 / 待官方核验」。
4. **决策权留人**：工作台只记录（打勾存本机 / 写回飞书阶段），不替用户决定投不投。
5. **增量处理省 token**：只处理新增 / 变化 / 在途 / 近 24h 邮件；已打分岗位不重跑。
