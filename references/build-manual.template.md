# 求职工作台搭建手册（模板 · 飞书驱动版）

> **这份文档是给朋友复刻工作台用的独立手册。** 任何 AI（GPT/Claude/豆包/Kimi）都能按它一步步执行；
> 不依赖 WorkBuddy 或任何平台。
>
> 使用方法：把下面所有 `{{...}}` 占位符替换成你的真实选择，整份发给 AI，让它按"步骤"一一实现。
> **核心前提：飞书多维表格是唯一数据源，本地 JSON 只是缓存。**

---

## 一、先确认你的个性化选择（6 件事）

```
{{USER_NAME}}       =
{{THEME}}           = （HP 羊皮纸 / 简约浅色 / 暗色仪表盘 / 自定义）
{{THEME_NOTES}}     = （色调 / 字体 / 装饰偏好）
{{AI_MODEL}}        = （GPT / Claude / 豆包 / Kimi …）
{{JD_MODE}}         = （复制Prompt / 自动API / 两者都要(推荐)）
{{FEISHU_BASE}}     = （飞书多维表格 Base 链接，例 https://xxx.feishu.cn/base/xxxx）
{{FEISHU_APP_PASSWORD}} = （飞书表 app_password / lark-cli 凭证；只存本地，绝不提交）
{{MATERIALS}}       = （求职清单 md / 简历 PDF / 无）
{{MODULES}}         = （home, calendar, kanban, jobs, profile, resumes, jdecide）
{{PRESET_CHOICE}}   = （极简 / 标准 / 全功能）
{{EXTRA_NOTES}}     = （任何其它偏好）
```

套餐默认包含：

| 套餐 | 模块 |
|------|------|
| 极简 Minimal | profile, resumes, kanban |
| 标准 Standard | + experiences, jdecide |
| 全功能 Full | + calendar, jobs, home |

挑完后，可单独加减 `{{MODULES}}` 里的项目。

---

## 二、目标架构（飞书为数据源）

**本地运行**的求职驾驶舱，**岗位 / 投递 / 日程数据来自飞书多维表格**；个人档案、简历 PDF 留本机。

```
<project>/
├── app.py                 # Flask 后端（含 /api/sync 拉飞书 + /api/jobs/<rid>/stage 写回）
├── index.html             # 单页 SPA（内联 CSS/JS）
├── theme-<name>.css       # 共享主题
├── data/                  # 本机私有（≠ 真相源）
│   ├── profile.json       # 本地（隐私）
│   ├── experiences.json   # 本地
│   ├── resumes_index.json # 本地
│   ├── resumes/
│   ├── jd_analysis.json   # 本地（JD 分析）
│   ├── config.json        # 飞书 app_password / API key（.gitignore，绝不提交）
│   └── cache.json         # 飞书同步缓存（jobs + events）
└── tools/
```

设计原则：共享主题（`theme-*.css`）；**飞书是唯一真相源，本地 `data/` 只存隐私类与缓存**。

---

## 三、步骤 1 — 准备环境

1. Python 3.10+ 和 Flask：`pip install flask`
2. 建项目目录并 `cd` 进去；准备 `data/` 目录。
3. **建飞书表**（若还没有）：按 `references/table-schema.md` 建「秋招投递记录 / 事件日程表 / 数据源 / 简历库」，
   拿到 Base 链接与 `app_password`；写进 `data/config.json`（**加进 .gitignore**）。

---

## 四、步骤 2 — 共享主题 `theme-<name>.css`

替换 `{{THEME}}` 决定的颜色字体（HP/简约/暗色 三选一或自定义）：

```css
:root{
  --bg:#e8dcc0; --panel:#f6edcf; --panel2:#efe2bf;
  --wood:#6b4e2e; --line:#d8c79a;
  --green:#1a472a; --gold:#caa53d; --red:#740001;
  --text:#2e2113; --muted:#8a7350;
  --shadow:0 3px 0 rgba(74,51,24,.3), 0 6px 14px rgba(74,51,24,.18);
}
body{font-family:"Songti SC","STSong",Georgia,serif;background:var(--bg);color:var(--text);}
```

---

## 五、步骤 3 — 后端 `app.py`（含飞书同步）

最小可跑骨架：JSON util + 主页 + 主题路由 + **`/api/sync` 拉飞书写 `cache.json`** +
`/api/jobs/<rid>/stage` 写回飞书 + profile / jdecide 示例模块。

```python
import os, json, time
from flask import Flask, request, send_file, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data"); os.makedirs(DATA, exist_ok=True)
CACHE = os.path.join(DATA, "cache.json")
PROFILE = os.path.join(DATA, "profile.json")
RESUME_KIT = os.path.join(DATA, "resume_kit.md")
JD = os.path.join(DATA, "jd_analysis.json")
CONFIG = os.path.join(DATA, "config.json")
app = Flask(__name__, static_folder=None)

def load_json(p, default):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default
def save_json(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
def load_config():
    return load_json(CONFIG, {})

@app.route("/")
def index(): return send_file(os.path.join(BASE, "index.html"))
@app.route("/theme-hp.css")
def theme(): return send_file(os.path.join(BASE, "theme-hp.css"))

# —— 飞书同步（核心）——
def feishu_pull(table_id):
    # 用 lark-cli / 开放 API bitable.records.list，返回记录列表
    # 失败抛异常 → 上层降级用本地 cache
    ...
@app.route("/api/sync", methods=["POST"])
def api_sync():
    try:
        jobs = feishu_pull("tblGqhdUssyDnxjf")      # 秋招投递记录
        events = feishu_pull("tblyDrmFAGyl3zT0")    # 事件日程表
        save_json(CACHE, {"jobs": jobs, "events": events, "synced_at": time.time()})
        return jsonify({"ok": True, "jobs": len(jobs), "events": len(events)})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502

@app.route("/api/jobs/<rid>/stage", methods=["POST"])
def api_stage(rid):
    stage = (request.json or {}).get("stage")
    # bitable.records.update(rid, {"投递阶段": stage})  # 仅用户明确操作调用
    return jsonify({"ok": True})

# profile（本地）
@app.route("/api/profile", methods=["GET","POST"])
def api_profile():
    if request.method == "POST":
        save_json(PROFILE, request.json or {}); return jsonify({"ok": True})
    return jsonify(load_json(PROFILE, {"_fields": [], "_custom": []}))

# jdecide：prompt + learn_list（见 assets 骨架完整版）
@app.route("/api/jd_analysis", methods=["GET","POST"])
def api_jd():
    if request.method == "POST":
        save_json(JD, request.json or {}); return jsonify({"ok": True})
    return jsonify(load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": [], "schema_version": 1}))

if __name__ == "__main__":
    app.run(port=5173, debug=False)
```

按 `{{MODULES}}` 增减路由；飞书 `app_password` 从 `load_config()` 读取，**绝不硬编码**。

---

## 五（续）、可选：接入 API 自动分析

若 `{{JD_MODE}}` 含"自动 API"（推荐"两者都要"），加 `/api/jd_analysis/mode` 与
`/api/jd_analysis/analyze`（见 `references/module-recipes.md` jdecide 段与 assets 骨架）。
不填密钥时自动退回复制 Prompt，完全可选。密钥放 `data/config.json`（.gitignore）或环境变量 `JD_API_KEY`。

---

## 六、步骤 4 — 前端 `index.html`

> **复制 `assets/index_skeleton.html` 到项目目录当 `index.html`，替换 `{{USER_NAME}}`、
> `{{PROJECT_NAME}}`、`{{AI_MODEL}}` 占位符即可。**

关键修复（已实现）：公司排序最新在上（`sortCompanies` 按 `created_at` 倒序）；
折叠按钮统一处理 `co`/`bco` 前缀；决策用单个原生 checkbox + 纯文本（禁 ⬜/✅ emoji）；
学习清单 `_deleted_gaps` 持久化；一键 `navigator.clipboard.writeText`；
**岗位/日程数据来自 `/api/sync` 后的 `cache.json`，个人档案/简历走本地接口**。

---

## 七、步骤 5 — 启动 & 验证

重启前先清端口（PowerShell）：
```powershell
$pids = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($p in $pids) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
```
启动：`python app.py`。验证：打开 http://127.0.0.1:5173；用 Python `urllib.request` 测路由；
Edge headless + `--remote-allow-origins=*` 截图核对布局。确认 `/api/sync` 能拉到飞书数据。

---

## 八、完整避坑清单（必读，含飞书）

1. **飞书是唯一真相源**：骨架绝不能是纯本地 JSON；本地只存隐私类 + 缓存。
2. Windows bash 引号/heredoc → 独立 `.py` 脚本。
3. Flask 在 venv；端口旧进程 → 重启前清 5173（PowerShell）。
4. headless 403 → `--remote-allow-origins=*`；curl 中文 JSON 400 → urllib。
5. 长 label 重叠 → `display:block` 纵向；折叠按钮 `isCo=co||bco`；detail 初始 `collapsed` 对齐。
6. 决策双 checkbox 错觉 → 单原生 checkbox + 纯文本；列表最新在上；学习清单删除 `_deleted_gaps`。
7. **隐私**：个人数据只存 `data/`；飞书 `app_password`、API `api_key` 绝不进 git（config.json 进 .gitignore）。
8. JSON `ensure_ascii=False`；API 返回先剥 ``` 围栏再解析；没密钥时前端温和提示退回复制模式。
9. 飞书写回仅限用户明确操作（拖拽/勾选），AI 不自主改「投递阶段/最终结果」。

---

## 九、进阶方案（可选）

1. 本地跑 vs 云分享（ngrok / CloudStudio，数据留本机）。
2. 多主题切换（`theme-*.css` 运行时换 `@import`）。
3. AI 分析两种模式都要（复制零配置 / API 一键写回）。
4. 数据源替代：飞书 ↔ Notion / 语雀 / Airtable；纯本地 JSON 仅离线兜底。
5. 移动端适配 `@media(max-width:880px)`；数据备份 `data/` 打包。

---

## 十、制作建议

1. **先锁定不可动摇前提（飞书），再抽象**。2. 先最小骨架再扩展。3. 模块化。
4. 截图验证。5. Prompt 精简。6. 决策权留人。7. 分享留占位符。8. 复盘用户纠错。

---

## 十一、跑通检查清单

- [ ] Python + Flask 已装
- [ ] 飞书表已建、`app_password` 在 `data/config.json`（已 .gitignore）
- [ ] `app.py` 启动后 5173 能开；`/api/sync` 能拉到飞书数据、`cache.json` 生成
- [ ] `@import` 主题生效
- [ ] profile 能增改（本地）
- [ ] kanban/jobs/calendar 数据来自飞书；看板拖拽写回飞书
- [ ] jdecide 能加公司/岗位/复制 Prompt/看板/学习清单；顶部有分析模式开关
- [ ] 重启前清 5173（PowerShell）
- [ ] `app_password` / `api_key` 不在代码里、`config.json` 已 .gitignore
- [ ] `data/*.json` 在 .gitignore

全部 ✅ 交付完成。
