# Module Recipes — 各板块构建配方（飞书驱动版）

> **前提**：岗位 / 投递 / 日程类数据**全部来自飞书多维表格**（见 `feishu-setup.md` / `table-schema.md`）。
> 本地 `data/` 只存：个人档案、简历 PDF、JD 分析、飞书缓存 `cache.json`。
> 每个模块独立可加可减，只构建 `{{MODULES}}` 里选中的。

---

## profile（📖 档案）— 本地

最基础的个人信息收集器，**只存本机，绝不写飞书**（隐私底线）。

- **数据**：`data/profile.json`（`_fields` 内置 + `_custom` 自定义）。
- **后端**：`GET/POST /api/profile`。
- **前端**：牛客式两列无框问答行 `.qa-row`（`grid-template-columns:120px 1fr auto`），长字段用 `.qa-row.full` 纵向布局（避免重叠）。
- **坑**：长 label 用 `display:block` 纵向；label 列宽 120px 防截断。

---

## experiences（📚 经历库 / STAR）— 本地

- **数据**：`data/experiences.json`（`items[].star` + `items[].qa[]` + `radar[]`）。
- **后端**：`GET/POST/DELETE /api/experiences`；雷达 `POST /api/experiences/radar`。
- **前端**：4 分类 tab（项目/社团/实习/策略）；STAR 卡弹窗内含「面试 Q&A 弹药库」。
- **坑**：弹窗内容多务必可滚动（`max-height` + `overflow:auto`）。

---

## resumes（🪶 简历库）— 本地

纯存放 + 文本提取（匹配已在 jdecide）。**只存本机**。

- **数据**：`data/resumes_index.json` + `data/resumes/*.pdf`。
- **后端**：`GET/POST/DELETE /api/resumes`；`POST /api/resumes/upload`（存 `data/resumes/`，写索引）；`GET /api/resumes/file/<path>`。
- **前端**：列表 + 上传（`<input type=file>` → FormData → fetch）。
- **坑**：上传用 `multipart/form-data`；中文文件名转义。

---

## kanban（📜 投递看板）— **飞书**

看板视图追踪投递阶段，**数据来自飞书 `秋招投递记录`**。

- **数据**：飞书表记录（经 `/api/sync` 缓存到 `data/cache.json` 的 `jobs[]`）。真相源是飞书。
- **后端**：
  - `POST /api/sync`：拉飞书两表 → 写 `cache.json`（见 feishu-setup）。
  - `POST /api/jobs/<rid>/stage`：改阶段 → 写回飞书对应行（用户明确操作才允许）。
- **前端**：按阶段分列（8 阶段：待判断/待投递/已投递/测评中/面试中/初筛挂/面试挂/放弃或关闭），
  卡片可拖拽或点按钮推进；顶部数量统计。
- **坑**：拖拽用 HTML5 drag / SortableJS；阶段变更立即 `fetch` 写回，乐观更新前先存旧值；
  飞书写入失败要回滚 UI 并提示。同步失败降级用本地 `cache.json`，不白屏。

---

## jobs（🧭 岗位库）— **飞书**

飞书「秋招投递记录」的检索 / 筛选视图（核心表）。

- **后端**：`/api/sync` 拉飞书 → `cache.json`；阶段写回同上。
- **前端**：按 p0/p1/p2 分组，卡片可展开看匹配理由 / JD 备注 / 官方链接 / 内推码 / 微调建议；
  支持搜索 + 按岗位方向 / 投递阶段筛选。
- **坑**：`priority` 枚举强制小写（p0/p1/p2/待确认）；飞书 `app_password` 存本地配置绝不进 git；
  同步失败降级用本地 cache。

---

## calendar（📅 日程）— **飞书**

飞书「事件日程表」同步的月视图，**数据来自飞书**。

- **后端**：`/api/sync` 同时拉 events；前端渲染月/周视图。
- **前端**：月历网格 + 事件点（测评/笔试/面试/投递截止），点开看详情。
- **坑**：时区统一本地；飞书 datetime 可能带时区后缀，解析兼容；倒计时用本地时间算。

---

## jdecide（🎯 岗位决策）— 核心模块（本地分析，可挂飞书岗位）

多 JD 对比 + 决策看板 + 学习清单。最复杂、坑最多。

- **数据**：`data/jd_analysis.json`（结构见 architecture.md）。可与飞书「秋招投递记录」的岗位联动
  （从飞书挑岗位 → 复制 JD 进来分析），但分析结果本身存本地。
- **后端**：
  - `GET/POST /api/jd_analysis`：整份读写。
  - `POST /api/jd_analysis/prompt`：从 `data/resume_kit.md` 读精简档案，拼装分析 Prompt 返回（前端一键复制给 `{{AI_MODEL}}`）。**Prompt 要精简**（26KB→6.5KB）。
  - `GET/POST /api/jd_analysis/learn_list`：聚合所有岗位 `analysis.gaps` 去重成学习清单；POST 接收 `{gap,status}` 或 `{delete:"..."}`。
  - `GET /api/jd_analysis/mode`：返回 `{api_available}`（是否检测到 `api_key`）。
  - `POST /api/jd_analysis/analyze`：**可选 API 模式**。调 OpenAI 兼容接口，未配置返回 `{ok:false, mode:"no_api"}` 前端退回复制模式。
- **前端**：录入/分析、看板、学习清单 三个 subtab + **分析方式分段开关**（📋 复制 Prompt / 🤖 自动分析）。
- **坑（逐条核对）**：
  1. 折叠按钮失效：`isCo = kind==="co"||kind==="bco"`。
  2. detail 初始错位：默认 `collapsed` 类 + 文字「▸ 展开详情」对齐。
  3. 双 checkbox 错觉：单个原生 `<input type=checkbox>` + 纯文本，禁 ⬜/✅ emoji。
  4. 最新在上：`sortCompanies()` 按 `created_at` 倒序。
  5. 学习清单删除：`_deleted_gaps` 持久化。
  6. 决策双向同步：录入页/看板页 toggle 同步。
  7. API 安全：`api_key` 只放环境变量 / `data/config.json`，绝不进 git；缺失时温和提示退回复制模式；模型返回先剥 ``` 围栏再解析。

---

## home（🏰 首页）— 混合

驾驶舱首页：进度概览 + DDL 聚合 + 装饰。

- **数据**：统计源自飞书 `cache.json`（jobs/events）+ 本地 profile。
- **前端**：6 张小统计卡（总岗位/未投递/已投递/面试中/Offer/已结束，占比别太大）、
  今日行动建议（今日日程 + 推荐优先投递）、DDL 汇总（7 天内聚合倒计时，可增删）、本周进度。
- **坑**：统计从 cache + 本地聚合，加载并发 fetch；装饰用 CSS 不挡功能。
