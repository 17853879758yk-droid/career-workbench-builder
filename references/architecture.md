# Architecture — 求职工作台（飞书驱动版）

## 总体架构

一个**本地运行**、**飞书多维表格为唯一数据源**的求职驾驶舱。三件套：

1. **Flask 后端** (`app.py`)：JSON 读写 + 静态文件服务 + **飞书同步 / 写回**。
2. **单页应用** (`index.html`)：所有 UI 在一个 HTML 里，CSS/JS 内联，nav 切换 `<section>`。
3. **飞书多维表格**（真相源）+ 本地 `data/`（隐私类数据 + 飞书缓存 `cache.json`）。

关键设计：**共享主题**（`theme-<name>.css` 抽变量，前后端 `@import` 复用）；
**真相源在飞书**，本地 `cache.json` 只是缓存 / 离线降级。

## 文件树

```
<project>/
├── app.py                 # Flask 后端（含 /api/sync、/api/jobs/<rid>/stage 写回飞书）
├── index.html             # 单页 app（内联 CSS/JS）
├── theme-hp.css           # 共享主题
├── data/                  # 本机私有（≠ 真相源）
│   ├── profile.json       # 基本信息 + 自定义（本地）
│   ├── experiences.json   # STAR 故事卡（本地）
│   ├── resumes_index.json # 简历索引（本地）
│   ├── resumes/           # 上传的简历 PDF（本地）
│   ├── jd_analysis.json   # JD 分析（本地）
│   ├── config.json        # 飞书 app_password / API key（.gitignore，绝不提交）
│   └── cache.json         # 飞书同步缓存（jobs[] + events[]）
└── tools/                 # 清端口 / 截图验证脚本
```

> 飞书表（秋招投递记录 / 事件日程表 / 数据源 / 简历库 / 面试记录）才是岗位与日程的真相源。

## Flask 后端要点

```python
import os, json, time
from flask import Flask, request, send_file, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data"); os.makedirs(DATA, exist_ok=True)
CACHE = os.path.join(DATA, "cache.json")
PROFILE = os.path.join(DATA, "profile.json")
JD = os.path.join(DATA, "jd_analysis.json")
app = Flask(__name__, static_folder=None)

def load_json(p, default):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default
def save_json(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

@app.route("/")
def index(): return send_file(os.path.join(BASE, "index.html"))
@app.route("/theme-hp.css")
def theme(): return send_file(os.path.join(BASE, "theme-hp.css"))

# —— 飞书同步（核心）：拉两表写 cache.json；失败抛异常由上层降级 ——
def feishu_pull(table_id): ...   # lark-cli / open api bitable.records.list
@app.route("/api/sync", methods=["POST"])
def api_sync():
    try:
        jobs = feishu_pull("tblGqhdUssyDnxjf")
        events = feishu_pull("tblyDrmFAGyl3zT0")
        save_json(CACHE, {"jobs": jobs, "events": events, "synced_at": time.time()})
        return jsonify({"ok": True, "jobs": len(jobs), "events": len(events)})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502

# —— 写回飞书：用户明确操作（拖拽/勾选）才允许 ——
@app.route("/api/jobs/<rid>/stage", methods=["POST"])
def api_stage(rid):
    stage = (request.json or {}).get("stage")
    # bitable.records.update(rid, {"投递阶段": stage})
    return jsonify({"ok": True})
```

要点：`static_folder=None`；`ensure_ascii=False`；岗位/日程读写都围绕飞书，本地 JSON 仅缓存。

## 前端单页模式

nav 切换 `.active` 显隐 `<section>`；URL 深链 `?tab=xxx&jt=yyy` 方便截图；数据交互统一
`fetch("/api/...")`。岗位/日程数据来自 `/api/sync` 后的 `cache.json`；个人档案/简历走本地接口。

## 数据结构 Schema

### cache.json（飞书缓存）
```json
{ "jobs": [ {"id":"recXXXX","公司":"","岗位方向":"","优先级":"p0","投递阶段":"待投递", ...} ],
  "events": [ {"id":"","事件名称":"","日期":"","状态":"待确认"} ],
  "synced_at": 1690000000 }
```
字段名/枚举严格对齐 `table-schema.md`（尤其优先级小写）。

### jd_analysis.json（jdecide，本地）
```json
{ "companies": [ {"id":"c1","name":"{{COMPANY}}","created_at":1690000000,
    "positions":[{"id":"p1","title":"","jd":"","decided":false,
      "analysis":{"match_score":9,"strengths":[],"gaps":[],"resume_advice":"","recommended_version":"","summary":""}}],
    "recommendation":""} ],
  "_gap_status": {}, "_deleted_gaps": [], "_schema_version": 1 }
```

## 路由清单（按模块）

| 模块 | 路由 |
|------|------|
| 基础 | `/`, `/theme-*.css` |
| 飞书 sync | `/api/sync` POST, `/api/jobs/<rid>/stage` POST |
| profile（本地） | `/api/profile` GET/POST |
| experiences（本地） | `/api/experiences` GET/POST/DELETE |
| resumes（本地） | `/api/resumes` GET/POST/DELETE, `/api/resumes/upload`, `/api/resumes/file/<path>` |
| jdecide | `/api/jd_analysis` GET/POST, `/api/jd_analysis/prompt` POST, `/api/jd_analysis/learn_list` GET/POST, `/api/jd_analysis/mode` GET, `/api/jd_analysis/analyze` POST |

## 共享主题路由

配色/字体/阴影抽进 `theme-*.css` 经 `/theme-*.css` 暴露，子页面 `@import` 复用，改主题只改一处。
