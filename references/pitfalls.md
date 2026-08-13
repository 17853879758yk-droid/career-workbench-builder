# Pitfalls, Alternatives & Tips — 避坑清单 + 进阶方案 + 制作建议

本文件是**强制阅读**。搭建工作台的任何阶段，都要逐条核对下面的坑；最后把
"进阶方案 + 制作建议"章节也带给用户，作为可选项。

---

## 〇、最高元教训（我们栽过的最大跟头）

**0. 抽象方法论时，绝不能丢掉项目的「不可动摇前提」。**
- 这个工作台的前提是：**飞书多维表格是唯一数据源**，本地 JSON 只是缓存。
- 我们第一次沉淀 Skill 时，把它抽象成一个「本地 Flask + JSON 的通用求职工具」，
  把飞书降级成「可选同步」——结果生成的脚手架根本连不上飞书，**不可用**。
- 用户原话：「整体工作台是基于飞书表格实现核心功能的，这个基础认知必须贯穿始终，绝不能遗漏。」
- **做法**：SKILL.md 第一条红线即「飞书是唯一真相源」；Phase 0 把飞书 base/app_password
  设为**必问项**（不是可选项）；所有岗位/日程数据走飞书，本地只存隐私类（档案/简历）。

---

## 一、完整避坑清单（每条都踩过）

### A. 环境与运行

1. **Windows 下 bash 引号 / heredoc 易错**
   - 含中文或 JSON 的逻辑写成独立 `.py` 脚本用托管 venv python 跑，不要塞 `bash -c` 或 heredoc。

2. **Flask 在 venv 里**
   - 用托管 venv 的 python（或自建 venv）跑 `app.py`；首次 `pip install flask`。

3. **5173 端口多个旧进程 → 改了 UI 不变 / 404**
   - 重启前用 PowerShell 清理监听 5173 的进程（`taskkill` 在 Git Bash 会被转义吞掉，PowerShell 才稳）。

4. **headless 截图 403**
   - Edge/Chrome 必须加 `--remote-allow-origins=*`。

5. **中文 JSON 用 curl 直传报 400**
   - 用 Python `urllib.request` 小脚本 POST，不要用 curl 内联中文 body。

### B. 前端布局与交互

6. **长 label 字段文字重叠** → 宽字段 `display:block` 纵向，值加 `max-height:240px;overflow:auto`。
7. **折叠按钮"点了没反应"** → `isCo = kind==="co"||kind==="bco"`；文本统一 `▾收起/▸展开`。
8. **detail 初始状态与文字错位** → 初始加 `collapsed` 类 + 文字「▸ 展开详情」对齐。
9. **决策勾选出现"两个 checkbox"** → 纯文本 + 单个原生 checkbox，禁用 ⬜/✅ emoji。
10. **列表顺序不符合直觉（最新在上）** → 渲染前 `sortCompanies()` 按 `created_at` 倒序。
11. **学习清单删除后复活** → 后端 `_deleted_gaps` 持久化。
12. **录入页/看板页决策不同步** → 任一侧 toggle 同时 patch 另一侧。

### C. 数据与安全（飞书相关）

13. **隐私底线**：个人档案 / 简历 PDF **只存本机 `data/`**，绝不写飞书或云；
    飞书 `app_password` 存本地配置，绝不进 git / 不出现在分享文档。
14. **JSON 中文转义**：所有 `json.dump(..., ensure_ascii=False)`。
15. **飞书写回权限**：「投递阶段」「最终结果」只能等用户明确指令才改（见 agent-prompt 铁律 2）；
    看板拖拽 / 勾选属用户明确操作可写回，AI 自主改阶段不可。
16. **API 密钥安全（岗位决策 API 模式）**：`api_key` 只放环境变量 `JD_API_KEY` 或
    本地 `data/config.json`（写进 .gitignore），绝不硬编码、绝不进 git；
    没密钥时前端温和提示退回复制模式，不 500。
17. **模型返回非纯 JSON**：设 `response_format=json_object`；后端先剥 ``` 围栏再 `json.loads`；
    解析失败返回可读错误并建议改用复制 Prompt 模式。
18. **增量同步省 token**：只处理新增/变化/在途/近 24h 邮件；已打分岗位不重跑（见 agent-prompt 铁律 6）。

---

## 二、进阶方案（带给用户的可选项）

1. **本地跑 vs 云端分享**：默认本地 Flask（隐私最好）；在线分享用 ngrok / CloudStudio / 内网穿透，数据仍留本机。
2. **多主题切换**：主题变量抽进 `theme-*.css`，运行时换 `@import` 目标。
3. **AI 分析：复制 Prompt 与自动调 API 两种都要**：复制模式零配置最稳；API 模式在
   `data/config.json` 写 `api_key/api_model/api_base` 后，前端切「🤖 自动分析」即一键写回。骨架两者都内置、运行时切换。
4. **数据源替代（飞书为主，其它可选）**：飞书 ↔ Notion / 语雀 / Airtable，同步模块可换；
   **纯本地 JSON 仅作离线兜底，不是真相源**。
5. **移动端适配**：`@media(max-width:880px)` 把多列降为单列（最初蓝图说先不做，至今未做）。
6. **数据备份 / 导出**：飞书本身是备份；本地 `data/` 整体打包即备份；清单/决策可导出 Markdown。

---

## 三、制作建议（方法论）

1. **先锁定不可动摇前提，再抽象**：抽象前先问「这个项目成立的前提是什么」（本例：飞书是唯一数据源）。
2. **先跑最小骨架，再扩展**：空壳 Flask + 空 `index.html` + `/api/sync` 跑通，再加模块。
3. **模块化**：每模块 = 一份 JSON + 一对路由 + 一个 `<section>` + 一段 JS。
4. **截图验证**：每个交互完成用 headless 截图看一眼。
5. **Prompt 精简**：喂 AI 的档案"够匹配不啰嗦"（26KB→6.5KB）。
6. **决策权留人**：工作台只记录（打勾/写回飞书阶段），不替用户决定投不投。
7. **分享留占位符**：`{{USER_NAME}}` / `{{THEME}}` / `{{FEISHU_BASE}}` 等占位，让对方填空。
8. **复盘用户的纠错**：把用户纠正过的认知偏差写进复盘文档，比功能清单更保值。
