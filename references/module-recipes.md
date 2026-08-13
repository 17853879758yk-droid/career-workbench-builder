# Module Recipes — 各板块构建配方

每个模块独立可加可减。下面按"数据 / 后端 / 前端 / 坑"四段给配方。只构建
`{{MODULES}}` 里选中的模块，其余不写。

---

## profile（📖 档案）

最基础的个人信息收集器。

- **数据**：`data/profile.json`（`_fields` 内置 + `_custom` 自定义）。
- **后端**：`GET/POST /api/profile`。POST 接收整个对象并 `save_json`。
- **前端**：一组"牛客式两列无框"问答行 `.qa-row`（`grid-template-columns:120px 1fr auto`），长字段用 `.qa-row.full` 纵向布局（避免重叠）。hover 出"✎编辑/➕"按钮。
- **坑**：长 label（如"项目1：项目概述"）别用横向 grid，用 `display:block` 纵向；label 列宽给到 120px 防截断。

---

## experiences（📚 经历库 / STAR）

把每段经历拆成 STAR 卡 + 面试 Q&A + 能力雷达。

- **数据**：`data/experiences.json`（`items[].star{s,t,a,r}` + `items[].qa[]` + `radar[]`）。
- **后端**：`GET/POST/DELETE /api/experiences`；`POST /api/experiences/radar` 更新雷达。
- **前端**：4 个分类 tab（项目/社团/实习/策略）；STAR 卡点开弹窗，弹窗内含"面试 Q&A 弹药库"折叠区。
- **坑**：雷达图用 Chart.js 或纯 SVG；弹窗内容多，务必可滚动（`max-height` + `overflow:auto`）。

---

## resumes（🪶 简历库）

纯存放，不做匹配分析（匹配已移到 jdecide）。

- **数据**：`data/resumes_index.json` + `data/resumes/*.pdf`。
- **后端**：`GET/POST/DELETE /api/resumes`；`POST /api/resumes/upload`（保存文件到 `data/resumes/`，写索引）；`GET /api/resumes/file/<path>` 回传文件。
- **前端**：列表 + "上传"按钮（`<input type=file>` → FormData → fetch）；每条显示名称/标签/下载链接。
- **坑**：上传用 `multipart/form-data`，别和 JSON 接口混；文件名中文要 `secure_filename` 或自行转义。

---

## kanban（📜 投递看板）

看板视图追踪投递阶段。

- **数据**：可复用飞书缓存 `data/cache.json` 的 `jobs[]`，或本地 `data/jobs.json`。
- **后端**：`POST /api/jobs/<rid>/stage` 改阶段并写回。
- **前端**：按阶段分列（意愿/已投/面试/offer/拒），卡片可拖拽或点按钮推进阶段。
- **坑**：拖拽用 HTML5 drag API 或 SortableJS；阶段变更立即 `fetch` 写回，乐观更新前先存旧值防失败。

---

## jobs（🧭 岗位库）

飞书联动的岗位清单（可选，需 app_password）。

- **后端**：`POST /api/sync` 拉飞书多维表格 → 写 `cache.json`；`POST /api/jobs/<rid>/stage` 写回飞书。
- **前端**：表格/卡片展示岗位，阶段变更按钮。
- **坑**：飞书 `app_password` 存本地配置，绝不进 git；同步失败要有降级（用本地 cache）。

---

## calendar（📅 日程）

飞书事件表同步的日程视图（可选）。

- **后端**：`/api/sync` 同时拉 events；前端渲染月/周视图。
- **前端**：简单月历网格 + 事件点；点开看详情。
- **坑**：时区统一用本地；飞书 datetime 字段可能带时区后缀，解析要兼容。

---

## jdecide（🎯 岗位决策）— 核心模块

多 JD 对比 + 决策看板 + 学习清单。最复杂、坑最多，重点对待。

- **数据**：`data/jd_analysis.json`（结构见 architecture.md）。
- **后端**：
  - `GET/POST /api/jd_analysis`：整份读写。
  - `POST /api/jd_analysis/prompt`：接收 `{company, positions[]}`，后端从
    `data/resume_kit.md` 读精简档案，拼装"分析 Prompt"返回（前端一键复制给
    `{{AI_MODEL}}`）。**Prompt 要精简**：只注入核心经历 + 按岗位池切片，砍掉
    待补清单等低价值块（原版从 26KB 压到 6.5KB）。
  - `GET/POST /api/jd_analysis/learn_list`：聚合所有岗位 `analysis.gaps` 去重成
    学习清单；POST 接收 `{gap,status}` 或 `{delete:"..."}`。
  - `GET /api/jd_analysis/mode`：返回 `{api_available}`（后端是否检测到
    `api_key`）。前端据此决定是否开放"自动分析"。
  - `POST /api/jd_analysis/analyze`：**可选 API 模式**。检测 `api_key`（环境变量
    `JD_API_KEY` 或 `data/config.json` 的 `api_key`），调 OpenAI 兼容接口
    `/chat/completions`，把分析 JSON 按位置顺序写回该公司各岗位 + `recommendation`；
    未配置返回 `{ok:false, mode:"no_api"}`，前端自动退回复制模式。
- **前端**：两个 subtab（📥 录入/分析、📊 看板）+ 第三个（📚 学习清单）。
  - **分析方式开关**：录入页顶部放一个分段开关「📋 复制 Prompt / 🤖 自动分析（调
    API）」。默认 `prompt`（零配置）；切到 `api` 且 `JD_API_AVAILABLE` 为真时，每个
    公司显示「🤖 自动生成分析」按钮调用 `/analyze`；未检测到密钥时给温和提示，
    **不报错阻断**。复制模式仍保留「🪄 生成并复制」+「📤 导入结果」。
  - **看板**：公司大方块 + 岗位小方块，每方块记录匹配分/优势/缺口/简历建议/推荐版本；右上"已决定 N/M"；每个岗位一个决策 checkbox。
  - **学习清单**：聚合 gap（×N 倍数 + 来源岗位 chip），状态 待补/学习中/已学，可删除，可导出 Markdown。
- **坑（最易翻车，逐条核对）**：
  1. **折叠按钮失效**：公司面板 `data-toggle="bco-xxx"`，toggle 文本分支必须同时处理 `co` 和 `bco` 前缀，否则点"收起"后文字变"展开详情"造成"没反应"的错觉。统一成 `isCo = kind==="co"||kind==="bco"`。
  2. **detail 初始错位**：详情折叠默认加 `collapsed` 类且文字"▸ 展开详情"，二者要对齐。
  3. **双 checkbox 错觉**：决策用单个原生 `<input type=checkbox>` + 纯文本"我决定投"，**绝不用 ⬜/✅ emoji**（看起来像第二个框）。
  4. **最新在上**：渲染前 `sortCompanies()` 按 `created_at` 倒序；新增公司 `push({created_at:Date.now()})`；旧数据无时间戳时按数组位置补。
  5. **学习清单删除**：后端 `_deleted_gaps` 持久化被删文本，`build_learn_list` 过滤；前端 confirm 后调删除接口。
  6. **决策双向同步**：录入页勾选 → 同时 patch 看板卡片（反之同理），避免切 tab 状态不一致。
  7. **API 集成安全**：`api_key` 只放环境变量 `JD_API_KEY` 或 `data/config.json`，
    **绝不硬编码进代码、绝不进 git**（config.json 写进 .gitignore）。密钥缺失时
    前端退回复制模式，不要让自动分析按钮"看起来能用却 500"。模型返回先 `response_format=json_object`，
    再**容错剥离 ``` 围栏**，解析失败给出可读错误并建议退回复制模式。

---

## home（🏰 首页）

驾驶舱首页：进度概览 / 快捷入口 / 装饰。

- **前端**：几个统计卡（已投数/面试数/offer 数）+ 各模块入口按钮 + 主题装饰。
- **坑**：统计从各 JSON 聚合，加载时并发 fetch；装饰用 CSS 不挡功能。
