# Pitfalls, Alternatives & Tips — 避坑清单 + 进阶方案 + 制作建议

本文件是**强制阅读**。搭建工作台的任何阶段，都要逐条核对下面的坑；最后把
"进阶方案 + 制作建议"章节也带给用户，作为可选项。

---

## 一、完整避坑清单（每条都踩过）

### A. 环境与运行

1. **Windows 下 bash 引号 / heredoc 易错**
   - 现象：含中文或 JSON 的命令在 Git Bash 里报语法错、中文变乱码。
   - 修法：凡是要跑中文/JSON 的逻辑，**写成独立 `.py` 脚本用托管 venv python 跑**，
     不要塞进 `bash -c` 或 heredoc。
   - 路径用正斜杠 `/c/Users/...` 或双引号包裹。

2. **Flask 不在托管 python，而在 venv**
   - 现象：`python -c "import flask"` 报 ModuleNotFoundError。
   - 修法：用 `C:/Users/Dell/.workbuddy/binaries/python/envs/default/Scripts/python.exe`
     （或自建 venv）跑 `app.py`。首次需 `pip install flask`。

3. **5173 端口多个旧 Flask 进程并存 → 路由 404 / 改了 UI 不变**
   - 现象：明明改了代码，页面还是旧的；或某路由返回旧错误。
   - 根因：旧 `app.py` 进程没死，新进程起不来或并存，浏览器命中的是旧进程。
   - 修法（**每次重启前必做**）：
     ```powershell
     $pids = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
     foreach ($p in $pids) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
     ```
     注意：Git Bash 下 `taskkill /F` 会被转义吞掉，**用 PowerShell 才稳**。

4. **headless 截图 403 Forbidden**
   - 现象：Edge/Chrome `--headless` + CDP 连 ws 时握手 403。
   - 修法：启动必须加 `--remote-allow-origins=*`：
     `msedge --headless=new --remote-allow-origins=* --remote-debugging-port=9444 about:blank`
   - Edge 路径：`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`。

5. **中文 JSON 用 curl 直传报 400**
   - 现象：`curl -d '{"jd":"中文"}'` 在 Windows 下编码异常返回 400。
   - 修法：用 Python `urllib.request` 小脚本 POST（`data=json.dumps(obj,ensure_ascii=False).encode()`），
     不要用 curl 内联中文 body。

### B. 前端布局与交互

6. **长 label 字段文字重叠**
   - 现象：".qa-row" 横向 grid 里长标题（如"项目1：项目概述"）和值叠在一起。
   - 修法：宽字段用 `.qa-row.full{grid-column:1/-1;display:block}`，标题与值纵向排列，
     值加 `max-height:240px;overflow:auto;white-space:pre-wrap`。

7. **折叠按钮"点了没反应"错觉**
   - 现象：点公司"收起"，文字变成"展开详情"，看起来像没生效。
   - 根因：toggle 文本分支只判断了 `kind==="co"`，没处理看板公司的 `bco-` 前缀。
   - 修法：`isCo = kind==="co" || kind==="bco"`；文本统一
     `▾ 收起 / ▸ 展开 / ▾ 收起详情 / ▸ 展开详情`。id 含 `-` 时用
     `parts.slice(1).join("-")` 还原，别用 `[,kind,id]=key.split("-")`。

8. **detail 初始状态与文字错位**
   - 现象：默认展开但文字写"▸ 展开详情"，用户以为点过。
   - 修法：初始就加 `collapsed` 类 + 文字"▸ 展开详情"，二者对齐。

9. **决策勾选出现"两个 checkbox"**
   - 现象：`<input checkbox>` 旁边又放了 `⬜/✅` emoji，看起来像第二个框。
   - 修法：纯文本"我决定投"/"决定投（已勾选）" + 单个原生 checkbox，emoji 不用于勾选。

10. **列表顺序不符合直觉（最新在上）**
    - 现象：按录入先后正序排，新增公司沉到最底。
    - 修法：渲染前 `sortCompanies()` 按 `created_at` 倒序；新增 `push({created_at:Date.now()})`；
      旧数据无时间戳按数组位置补。

11. **学习清单删除后复活**
    - 现象：删了的 gap 下次又出现。
    - 修法：后端 `_deleted_gaps` 数组持久化被删文本，`build_learn_list` 过滤；
      前端 confirm 后调 `POST {delete:"..."}`。

12. **录入页/看板页决策不同步**
    - 现象：一边勾了另一边没变。
    - 修法：任一侧 toggle 时同时 patch 另一侧 DOM（或统一 save 后双 render）。

### C. 数据与安全

13. **隐私底线**
    - 个人档案 / 简历 PDF / 自定义 DDL **只存本机 `data/`**，绝不写进飞书或任何云。
    - 飞书 `app_password` 存本地配置，绝不进 git / 不出现在分享的 manual 里。

14. **JSON 中文转义**
    - 所有 `json.dump(..., ensure_ascii=False)`，否则中文变 `\uXXXX` 难读且易错。

15. **API 密钥安全（岗位决策的 API 模式）**
    - `api_key` 只放环境变量 `JD_API_KEY` 或本地 `data/config.json`，**绝不硬编码进
      `app.py`、绝不进 git**；`config.json` 必须写进 `.gitignore`（和 `*.json` 数据一起）。
    - 优先环境变量：`.env` 文件也别提交。分享 manual 时只写"在哪填密钥"，不贴真实密钥。
    - 后端没检测到密钥时，前端"自动分析"开关应温和提示、退回复制模式，而不是 500 报错。

16. **模型返回非纯 JSON**
    - 调 API 时设 `response_format={"type":"json_object"}`（OpenAI / DeepSeek / Kimi 等兼容）。
    - 但模型仍可能包 ```json 围栏或前后解释文字——后端**先剥围栏再 `json.loads`**，
      解析失败返回可读错误并建议"改用复制 Prompt 模式"，不要静默写入空分析。
    - 不同厂商字段略有差异：Claude 走 Anthropic SDK（或兼容网关），上述 `/chat/completions`
      形态对 OpenAI 系生效；若某厂商拒 `response_format`，删掉该行即可。

---

## 二、进阶方案（带给用户的可选项）

1. **本地跑 vs 云端分享**
   - 默认本地 Flask（隐私最好）。
   - 想分享给朋友在线看：用 CloudStudio / 内网穿透部署静态版；但个人数据仍留本机。

2. **多主题切换**
   - 主题变量已抽进 `theme-*.css`，可做"亮/暗"或"HP/简约"切换按钮，运行时换 `@import` 目标。

3. **AI 分析：复制 Prompt 与自动调 API 两种都要**
   - 复制模式（默认）：生成 Prompt → 复制给 `{{AI_MODEL}}` → 粘回 JSON（最稳、零配置、不暴露密钥）。
   - API 模式（可选）：在 `data/config.json` 写 `{"api_key":"...","api_model":"gpt-4o-mini",
     "api_base":"https://api.openai.com/v1"}`（或设环境变量 `JD_API_KEY`/`JD_API_BASE`/`JD_API_MODEL`），
     前端切到「🤖 自动分析」即一键调 OpenAI 兼容接口把分析 JSON 写回，省去手动粘贴。
   - 骨架**同时内置两种 + 运行时开关**，用户自己决定用哪种；没填密钥时 API 模式自动隐藏。
   - 想换模型：改 `api_model` 即可（DeepSeek / Kimi / 通义 等绝大多数都兼容同一接口）。

4. **数据源替代**
   - 飞书多维表格 ↔ Notion / 语雀 / Airtable：同步模块可换成任意支持 API 的表。
   - 不想接云：纯本地 JSON 也能跑全套（除 sync/calendar 实时性）。

5. **移动端适配**
   - 加 `@media(max-width:880px)` 把多列 grid 降为单列；看板小方块改纵向流。

6. **数据备份 / 导出**
   - `data/` 整体打包即备份；学习清单、决策看板可一键导出 Markdown 贴语雀/Notion。

---

## 三、制作建议（方法论）

1. **先跑最小骨架，再扩展**
   - 不要一上来写全功能。先让 `app.py` + 空 `index.html` + 一个 `/api/data` 跑通，
     再加模块。每加一个模块重启验证一次。

2. **模块化思维**
   - 每个模块 = 一份 JSON + 一对路由 + 一个 `<section>` + 一段 JS。互相独立，删模块只删这四类。

3. **截图验证习惯**
   - 每完成一个交互（折叠/勾选/排序），用 headless 截图看一眼，比盲信代码稳。

4. **Prompt 精简原则**
   - 喂给 AI 的档案要"够匹配、不啰嗦"：核心经历 + 按岗位池切片即可，砍掉待补清单、
     四版映射等低价值块。原版 prompt 从 26KB 压到 6.5KB，GPT 返回质量反而更聚焦。

5. **决策权留给用户**
   - 像"决定投不投"这种判断，工作台只做记录（打勾 + 存本机），**不自动写回飞书/不替用户决定**。
     保持"工具辅助、人做主"的边界。

6. **分享时留占位符**
   - 给朋友的 manual 用 `{{USER_NAME}}` / `{{THEME}}` / `{{AI_MODEL}}` 等占位，
     让对方填空而非改你的个人信息。
