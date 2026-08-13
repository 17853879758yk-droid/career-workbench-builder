# Career Workbench Builder · 求职工作台搭建 Skill

> 一个 WorkBuddy Skill：把零散的求职资料，沉淀成一个**私有、本地可运行的求职工作台**（Web 应用），并内置岗位决策模块，让「投不投、投哪家」从凭感觉变成可横向对比的理性决策。

## 这个工作台解决什么

- **信息分散**：简历、个人档案、经历故事、投递进度散落在各处 → 集中到一处私有应用。
- **凭感觉投递**：多个岗位 / 多家公司难比较 → 看板横向对比匹配度、优势、短板。
- **方法论不复用**：自己摸索出的流程难分享 → 生成可移植文档，朋友在任何 AI（GPT / Claude / 豆包）里都能复刻。

## 工作台包含什么（模块可自由增减）

| 模块 | 说明 |
|---|---|
| 个人档案 profile | 精简档案，作为岗位分析的依据 |
| 简历母版 resumes | 多版本简历管理 |
| 经历故事 experiences | STAR 故事库 |
| 投递看板 kanban | 进度追踪 |
| **岗位决策 jdecide（核心）** | 录入公司与岗位 JD → 生成分析 → 看板对比 → 学习清单 |
| 日历 calendar / 首页 home | 可选 |

预设套餐：**极简**（档案+简历+看板）/ **标准**（+经历+岗位决策）/ **全功能**（+日历+投递+首页）。

## 岗位决策模块：完整工作链路

1. **录入**：添加公司 → 添加岗位 → 粘贴该岗位 JD。
2. **分析（两种模式）**：
   - **复制 Prompt 模式（默认，零配置）**：一键生成分析 Prompt → 复制到你自己的 AI（GPT / Claude / 豆包）→ 把返回的 JSON 粘回工作台。
   - **调用 API 模式（可选）**：在 `data/config.json` 填入 API Key，直接让模型分析并把结果写回，省去手动粘贴。
3. **看板**：横向对比多家公司的匹配度、优势、短板、简历建议、推荐版本；每个岗位一个「我决定投」勾选。
4. **学习清单**：自动聚合所有岗位的短板（gap），生成跨岗位学习清单，可标记进度、可导出。

## 怎么用这个 Skill

1. 在 WorkBuddy 里「从 zip 安装」本 Skill（或直接放到 skills 目录）。
2. 运行后，Skill 会先追问你四件事：视觉主题风格、岗位分析用哪个 AI 模型、你手上已有的材料、要保留哪些模块。
3. 它 scaffold 出一个可运行项目（Flask 后端 + 单页前端 + 共享主题 CSS）。
4. 流程中**强制规避**我们踩过的坑：Windows 命令行引号、开发端口占用、无头截图 403、布局重叠、折叠开关文案 bug 等。
5. 最后自动产出 `build-manual.md`——一份纯文本搭建指南，方便在非 WorkBuddy 的 AI 里复刻。

## 给非 WorkBuddy 用户

Skill 运行后会生成 `build-manual.md`，可直接粘到 GPT / Claude / 豆包 使用，无需 WorkBuddy。

## 数据源

默认**本地 JSON 文件**（隐私最好，数据只在本机）。可选接入**飞书多维表格**作为数据源（需 `app_password`，已做降级与隐私处理）。

## 目录结构（Skill 本身）

```
career-workbench-builder/
├── SKILL.md
├── references/   # architecture / module-recipes / pitfalls / build-manual 模板
├── assets/       # 可运行骨架 app_skeleton.py / index_skeleton.html / theme-hp.css
└── README.md
```

## License

MIT（随你改、随你发）。
