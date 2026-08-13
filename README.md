# Career Workbench Builder · 求职工作台搭建 Skill（飞书驱动）

> 一个 WorkBuddy Skill：以**飞书多维表格为唯一数据源**，把飞书里的秋招投递数据，沉淀成一个
> **私有、本地可运行的求职驾驶舱** Web 应用，并配套一份**飞书求职信息搜集 / 管理 Agent** 的
> 可复用指令。让「投不投、投哪家」从凭感觉变成可横向对比的理性决策。

## ⚠️ 不可动摇的前提

**飞书多维表格是这个工作台的唯一真相源。** 岗位 / 投递 / 日程数据全部读飞书写飞书；
本地 `data/` 只存隐私类（个人档案、简历 PDF）和飞书缓存 `cache.json`。
任何把骨架写成「纯本地 JSON」的做法都是错的、不可用的——这是我们第一次沉淀时栽过的最大跟头。

## 这个工作台解决什么

- **信息分散**：简历、档案、投递进度散落 → 集中到飞书一处，仪表盘可视化。
- **凭感觉投递**：多岗位 / 多公司难比较 → 看板横向对比匹配度、优势、短板。
- **方法论不复用**：自己的流程难分享 → 生成可移植文档，朋友在任何 AI（GPT / Claude / 豆包）里复刻。

## 工作台包含什么（模块可自由增减）

| 模块 | 数据来源 |
|---|---|
| 个人档案 profile（本地） | 本机 `data/`，网申可复制 |
| 简历库 resumes（本地） | 本机 `data/resumes/`，PDF + 文本提取 |
| 经历库 experiences（本地） | 本机 `data/` |
| 投递看板 kanban（飞书） | 飞书「秋招投递记录」 |
| 岗位库 jobs（飞书） | 飞书「秋招投递记录」 |
| 日程日历 calendar（飞书） | 飞书「事件日程表」 |
| 岗位决策 jdecide（本地分析） | `data/jd_analysis.json`，可按飞书岗位联动 |
| 首页 home（混合） | 飞书统计 + 本地 |

预设套餐：**极简**（档案+简历+看板）/ **标准**（+经历+岗位决策）/ **全功能**（+日历+岗位库+首页）。

## 岗位决策模块：完整工作链路

1. **录入**：添加公司 → 添加岗位 → 粘贴 JD（也可从飞书岗位复制 JD 进来）。
2. **分析（两种模式）**：
   - **复制 Prompt 模式（默认，零配置）**：一键生成分析 Prompt → 复制到你自己的 AI → 把返回的 JSON 粘回。
   - **调用 API 模式（可选）**：`data/config.json` 填 API Key，一键调用模型分析并写回（需你配置）。
3. **看板**：横向对比多家公司匹配度、优势、短板、简历建议、推荐版本；每个岗位「我决定投」勾选。
4. **学习清单**：聚合所有岗位短板（gap），生成跨岗位学习清单，可标记进度、可导出。

## 附带的飞书求职 Agent 指令

`references/agent-prompt.md` 是一份可直接复用的**飞书求职信息搜集 / 管理 Agent** operative prompt：
求职目标、铁律、岗位方向 8 类判定、录入规则、链接读取降级、内推录入、多岗位拆分、
状态下一步、输出格式。权威prompt原文在用户飞书文档：
`https://mcnub3467mno.feishu.cn/docx/XDNGdCLe9o1E6FxS6QMcP5EXn6b`
飞书秋招信息管理表格：https://mcnub3467mno.feishu.cn/base/SFE8bXdNJaxbt3srksFcuzQAnTh?table=ldx7we3QgOJs5qee 内含新旧两版prompt以及使用手册，直接用prompt v2就行

## 怎么用这个 Skill

1. WorkBuddy 里「从 zip 安装」本 Skill（或放 skills 目录）。
2. 运行后先追问：**飞书 Base + app_password（必问）**、主题、AI 模型、JD 模式、已有材料、模块。
3. scaffold 出可运行项目（Flask + 单页前端 + 共享主题）。
4. 强制规避避坑清单（含「遗忘飞书」元教训、Windows 引号、端口占用、403、布局重叠等）。
5. 产出 `build-manual.md`——纯文本搭建指南，方便非 WorkBuddy 的 AI 复刻。

## 目录结构（Skill 本身）

```
career-workbench-builder/
├── SKILL.md
├── references/
│   ├── retrospective.md     # 复盘中枢：功能演进/核心功能/踩坑/用户纠错/保留与舍弃/决策
│   ├── feishu-setup.md      # 飞书 Base、表、同步/写回、app_password、隐私、降级
│   ├── table-schema.md      # 5 表字段 + 优先级枚举 + 方向判定
│   ├── agent-prompt.md      # 飞书求职 Agent 完整 operative prompt
│   ├── module-recipes.md    # 各模块配方（飞书同步）
│   ├── pitfalls.md          # 避坑清单（含遗忘飞书元教训）+ 进阶 + 建议
│   ├── architecture.md      # 文件树、Schema、路由（飞书为数据源）
│   └── build-manual.template.md
├── assets/                  # app_skeleton.py / index_skeleton.html / theme.css
└── README.md
```

## License

MIT（随你改、随你发）。
