# 求职工作台搭建手册（模板）

> **这份文档是给朋友复刻工作台用的独立手册。** 任何 AI（GPT/Claude/豆包/Kimi）都能按
> 它一步步执行；不依赖 WorkBuddy 或任何平台。
>
> 使用方法：把下面所有 `{{...}}` 占位符替换成你的真实选择，整份发给 AI，让它按"步骤"
> 一一实现。

---

## 一、先确认你的个性化选择（5 件事）

```
{{USER_NAME}}       =
{{THEME}}           = （HP 羊皮纸 / 简约浅色 / 暗色仪表盘 / 自定义）
{{THEME_NOTES}}     = （色调 / 字体 / 装饰偏好）
{{AI_MODEL}}        = （GPT / Claude / 豆包 / Kimi …）
{{JD_MODE}}         = （复制Prompt / 自动API / 两者都要(推荐)）
{{MATERIALS}}       = （求职清单 md / 飞书多维表格 app_password / 简历 PDF / 无）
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

挑完后，可以单独加减 `{{MODULES}}` 里的项目。

---

## 二、目标架构

**纯本地**、**零云依赖**的求职驾驶舱：

```
<project>/
├── app.py                 # Flask 后端
├── index.html             # 单页 SPA（内联 CSS/JS）
├── theme-<name>.css       # 共享主题（改主题改这里）
├── data/                  # 个人数据，本机私有
│   ├── profile.json
│   ├── experiences.json
│   ├── resumes_index.json
│   ├── resumes/
│   └── jd_analysis.json   # 如果 jdecide 模块
└── tools/                 # 可选：清端口、截图验证脚本
```

设计原则：
- **共享主题**：配色/字体/阴影抽进 `theme-*.css`，前后端共用。
- **个人数据只在本机**：隐私底线，绝不写飞书/云。

---

## 三、步骤 1 — 准备环境

1. 安装 Python 3.10+ 和 Flask：`pip install flask`
2. 建项目目录并 `cd` 进去。
3. 准备 `data/` 目录。

---

## 四、步骤 2 — 共享主题 `theme-<name>.css`

把下面这块替换 `{{THEME}}` 决定的具体颜色和字体（HP/简约/暗色 三选一或自定义）。

```css
:root{
  --bg:#e8dcc0; --panel:#f6edcf; --panel2:#efe2bf;
  --wood:#6b4e2e; --line:#d8c79a;
  --green:#1a472a; --gold:#caa53d; --orange:#b8860b; --red:#740001;
  --text:#2e2113; --muted:#8a7350;
  --shadow:0 3px 0 rgba(74,51,24,.3), 0 6px 14px rgba(74,51,24,.18);
}
body{font-family:"Songti SC","STSong",Georgia,serif;background:var(--bg);color:var(--text);}
```

---

## 五、步骤 3 — 后端 `app.py`

最小可跑骨架（含 JSON util + 主页 + 主题路由 + profile/jdecide 两个示例模块）。

```python
import os, json
from flask import Flask, request, send_file, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data"); os.makedirs(DATA, exist_ok=True)
PROFILE   = os.path.join(DATA, "profile.json")
RESUME_KIT = os.path.join(DATA, "resume_kit.md")
JD        = os.path.join(DATA, "jd_analysis.json")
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

# profile
@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    if request.method == "POST":
        save_json(PROFILE, request.json or {}); return jsonify({"ok": True})
    return jsonify(load_json(PROFILE, {"_fields": [], "_custom": []}))

# jdecide：含 prompt + learn_list
@app.route("/api/jd_analysis", methods=["GET", "POST"])
def api_jd():
    if request.method == "POST":
        save_json(JD, request.json or {}); return jsonify({"ok": True})
    return jsonify(load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": [], "schema_version": 1}))

@app.route("/api/jd_analysis/prompt", methods=["POST"])
def api_jd_prompt():
    body = request.json or {}; pos = body.get("positions", [])
    if not pos: return jsonify({"ok": False, "error": "no positions"}), 400
    archive = open(RESUME_KIT, encoding="utf-8").read().strip() if os.path.exists(RESUME_KIT) else "（未提供档案）"
    pos_text = "\n\n".join(f"【岗位 {i+1}：{p.get('title','')}】\n{p.get('jd','')}" for i, p in enumerate(pos))
    prompt = ("你是资深招聘官，请严格基于【我的真实档案】做分析。\n\n"
              f"【我的真实档案】\n{archive}\n\n"
              f"【目标公司】{body.get('company','')}\n\n"
              f"【待分析岗位 JD】\n{pos_text}\n\n"
              "请对每个岗位输出 JSON 数组，元素含 match_score(1-10)、strengths[]、gaps[]、"
              "resume_advice、recommended_version、summary。最后给 cross_position 跨岗位建议。")
    return jsonify({"ok": True, "prompt": prompt})

@app.route("/api/jd_analysis/learn_list", methods=["GET", "POST"])
def api_learn():
    jd = load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": []})
    if request.method == "POST":
        b = request.json or {}
        if b.get("delete"):
            jd.setdefault("_deleted_gaps", []).append(b["delete"])
        elif b.get("gap"):
            jd.setdefault("_gap_status", {})[b["gap"]] = b.get("status", "待补")
        save_json(JD, jd); return jsonify({"ok": True})
    bucket = {}
    for c in jd.get("companies", []):
        for p in c.get("positions", []):
            for g in (p.get("analysis") or {}).get("gaps", []):
                bucket.setdefault(g, {"count": 0, "sources": []})
                bucket[g]["count"] += 1
                if c["name"] not in bucket[g]["sources"]: bucket[g]["sources"].append(c["name"])
    items = [{"gap": g, "count": v["count"], "sources": v["sources"],
              "status": jd.get("_gap_status", {}).get(g, "待补")}
             for g, v in bucket.items() if g not in jd.get("_deleted_gaps", [])]
    items.sort(key=lambda x: (-x["count"], x["gap"]))
    return jsonify({"ok": True, "items": items})

if __name__ == "__main__":
    app.run(port=5173, debug=False)
```

按 `{{MODULES}}` 增减路由：选 `experiences` 加 `/api/experiences`，选 `resumes` 加上传/下载路由，等等。

---

## 五（续）、可选：接入 API 自动分析

如果你选了 `{{JD_MODE}}` 含"自动 API"（推荐"两者都要"），再加下面这段。**不填密钥时
自动退回复制 Prompt，所以完全可选。**

1. 在 `data/` 下新建 `config.json`（**写进 .gitignore，绝不提交**）：

```json
{
  "api_key": "sk-xxxx",
  "api_model": "gpt-4o-mini",
  "api_base": "https://api.openai.com/v1"
}
```

> 或用环境变量（更安全）：`JD_API_KEY` / `JD_API_BASE` / `JD_API_MODEL`。
> 兼容 OpenAI 系的几乎所有厂商（DeepSeek / Kimi / 通义 等），改 `api_base`+`api_model` 即可。

2. 在 `app.py` 里加两个路由（复制 Prompt 的 `build_jd_prompt` 已存在，复用它）：

```python
import os, json, urllib.request, urllib.error

CONFIG = os.path.join(DATA, "config.json")
def load_config():
    return load_json(CONFIG, {})

@app.route("/api/jd_analysis/mode")
def api_jd_mode():
    cfg = load_config()
    api_key = os.environ.get("JD_API_KEY") or cfg.get("api_key")
    return jsonify({"api_available": bool(api_key)})

@app.route("/api/jd_analysis/analyze", methods=["POST"])
def api_jd_analyze():
    cfg = load_config()
    api_key = os.environ.get("JD_API_KEY") or cfg.get("api_key")
    if not api_key:
        return jsonify({"ok": False, "mode": "no_api", "error": "未配置 API：请在 data/config.json 写 api_key 或设环境变量 JD_API_KEY"}), 400
    api_base = (os.environ.get("JD_API_BASE") or cfg.get("api_base") or "https://api.openai.com/v1").rstrip("/")
    api_model = os.environ.get("JD_API_MODEL") or cfg.get("api_model") or cfg.get("model") or "gpt-4o-mini"
    body = request.json or {}
    company = body.get("company", ""); positions = body.get("positions", [])
    if not positions:
        return jsonify({"ok": False, "error": "该公司下还没有岗位 JD"}), 400
    user_prompt = build_jd_prompt(company, positions)
    system_prompt = ("你是资深招聘官。严格基于【我的真实档案】分析，不要编造。只输出 JSON，"
                     "不要解释、不要 Markdown 代码块。结构：{\"positions\":[ 每岗位含 "
                     "match_score(1-10 整数)、strengths[]、gaps[]、resume_advice、"
                     "recommended_version、summary ], \"cross_position\": \"跨岗位建议\"}。")
    payload = {"model": api_model,
               "messages": [{"role":"system","content":system_prompt},{"role":"user","content":user_prompt}],
               "temperature": 0.3, "response_format": {"type": "json_object"}}
    req = urllib.request.Request(api_base + "/chat/completions",
            data=json.dumps(payload).encode(), headers={"Content-Type":"application/json","Authorization":"Bearer "+api_key}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            content = json.loads(resp.read().decode())["choices"][0]["message"]["content"]
    except Exception as e:
        return jsonify({"ok": False, "error": f"API 调用失败：{e}"}), 502
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n",1)[-1]; content = content.strip("`")
        s, e = content.find("{"), content.rfind("}"); content = content[s:e+1] if s!=-1 and e!=-1 else content
    try:
        result = json.loads(content)
    except Exception:
        return jsonify({"ok": False, "error": "模型返回不是合法 JSON，请改用复制 Prompt 模式", "raw": content[:500]}), 502
    arr = result.get("positions", []) if isinstance(result, dict) else result
    rec = result.get("cross_position", "") if isinstance(result, dict) else ""
    jd = load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": []})
    co = next((c for c in jd.get("companies", []) if c.get("name") == company), None)
    if co is not None:
        for i, p in enumerate(co.get("positions", [])):
            if i < len(arr): p["analysis"] = arr[i]
        co["recommendation"] = rec
        save_json(JD, jd)
    return jsonify({"ok": True, "positions": arr, "recommendation": rec})
```

3. 前端 `index.html` 在录入页加一个分段开关（📋 复制 Prompt / 🤖 自动分析），切到
   `api` 时显示「🤖 自动生成分析」按钮调 `/analyze`；`/api/jd_analysis/mode` 返回
   `api_available=false` 时只给温和提示，不报错。复制模式保留「🪄 生成并复制」+「📤 导入结果」。

---

## 六、步骤 4 — 前端 `index.html`

单页 SPA 骨架：nav + section 切换 + `@import` 主题 + profile 简化 + jdecide 完整
（录入/看板/学习清单 三 subtab）。

> **复制 `references/sample-index-skeleton.html` 到项目目录当 `index.html`，替换
> `{{USER_NAME}}`、`{{PROJECT_NAME}}`、`{{AI_MODEL}}` 三处占位符即可。**

需要的关键模块代码（已实现坑修复）：

- **公司排序最新在上**：`sortCompanies()` 按 `created_at` 倒序；新增时
  `push({created_at:Date.now()})`。
- **折叠按钮**：统一处理 `co` 和 `bco` 前缀（`isCo = kind==="co"||kind==="bco"`）；
  文本统一 `▾ 收起 / ▸ 展开 / ▾ 收起详情 / ▸ 展开详情`；id 还原用
  `parts.slice(1).join("-")`。
- **决策勾选**：单个原生 `<input type=checkbox>` + 纯文本"我决定投"，**禁用 ⬜/✅
  emoji**（防止看起来像第二个框）。
- **学习清单删除**：后端 `_deleted_gaps` 持久化被删文本，`build_learn_list` 过滤；
  前端 `confirm` 后调删除接口。
- **一键复制**：生成 Prompt 后立即 `navigator.clipboard.writeText(j.prompt)` + toast。

—

## 七、步骤 5 — 启动 & 验证

启动前先**清理端口**（**每次重启必做**，否则你会一直改老代码、看老页面）：

```powershell
$pids = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($p in $pids) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
```

启动：

```bash
python app.py
```

验证：
- 浏览器打开 http://127.0.0.1:5173 看 UI
- 用 **Python `urllib.request`** 测关键路由（不要用 `curl` 内联中文 JSON，会编码报错）
- 用 Edge headless + `--remote-allow-origins=*` 截图验证布局（见踩坑 4）

—

## 八、完整避坑清单（必读）

下面这些坑原版全踩过，逐条核实不要跳。

### A. 环境与运行

1. **Windows bash 引号 / heredoc 易错**
   含中文或 JSON 的逻辑写成独立 `.py` 脚本跑，不要塞 `bash -c` 或 heredoc。

2. **Flask 在 venv 里**
   用 `python -m venv venv && venv\Scripts\activate && pip install flask`，或用
   系统自带的 venv。

3. **端口多个旧进程并存 → 改了 UI 不变 / 404**
   重启前必跑上面"清理端口"的 PowerShell 块。**Git Bash 下 `taskkill /F` 会被
   转义吞掉，PowerShell 才稳。**

4. **headless 截图 403**
   Edge/Chrome 必须加 `--remote-allow-origins=*`。

5. **curl 含中文 JSON 报 400**
   改用 Python `urllib.request`：`data=json.dumps(obj, ensure_ascii=False).encode()`。

### B. 前端布局与交互

6. **长 label 字段重叠**
   用 `display:block` 纵向布局，值加 `max-height:240px;overflow:auto;white-space:pre-wrap`。

7. **折叠按钮"点了没反应"**
   根因：toggle 文本分支没处理 `bco-` 前缀。修法见步骤 4。

8. **detail 初始错位**
   初始就加 `collapsed` 类 + 文字"▸ 展开详情"。

9. **决策出现"两个 checkbox"**
   不要用 ⬜/✅ emoji，纯文本 + 单个原生 checkbox。

10. **列表最新在上**
    渲染前 sort by `created_at` desc。旧数据无时间戳按数组位置补。

11. **学习清单删除后复活**
    `_deleted_gaps` 持久化。

12. **决策不同步**
    任一侧 toggle 时同时 patch 另一侧 DOM（或双 render）。

### C. 数据与安全

13. **隐私底线**
    个人数据只存 `data/`，绝不写飞书/云。`app_password` 不进 git。

14. **JSON 中文转义**
    所有 `json.dump(..., ensure_ascii=False)`。

15. **API 密钥安全**：`api_key` 只放环境变量 `JD_API_KEY` 或本地 `data/config.json`，
    绝不硬编码、绝不进 git（`config.json` 写进 .gitignore）。没密钥时前端退回复制模式。

—

## 九、进阶方案（可选）

1. **本地跑 vs 云分享**：默认本地 Flask。需要在线分享用 ngrok / CloudStudio / 内网穿透，但个人数据仍留本机。
2. **多主题切换**：主题抽进 `theme-*.css`，运行时换 `@import` 目标。
3. **AI 分析：复制 Prompt 与自动 API 两种都要**：复制模式零配置最稳；API 模式在
    `data/config.json` 写 `api_key`/`api_model`/`api_base` 后，前端切「🤖 自动分析」即一键写回，
    省去手动粘贴。骨架两者都内置、运行时切换。
4. **数据源替代**：飞书 ↔ Notion / 语雀 / Airtable。不想接云：纯本地 JSON 也能跑。
5. **移动端适配**：加 `@media(max-width:880px)` 把多列降为单列。
6. **数据备份**：`data/` 整体打包即备份；学习清单/决策一键导出 Markdown。

—

## 十、制作建议（方法论）

1. **先跑最小骨架，再扩展**：先让空壳 Flask + 空 `index.html` + 一个 `/api/data` 跑通，再加模块。
2. **模块化思维**：每个模块 = 一份 JSON + 一对路由 + 一个 `<section>` + 一段 JS。
3. **截图验证习惯**：每个交互完成用 headless 截图看一眼，比盲信代码稳。
4. **Prompt 精简原则**：喂 AI 的档案要"够匹配不啰嗦"，待补清单/四版映射等低价值块都砍掉。
5. **决策权留给人**：工作台只记录（打勾存本机），不替用户决定、不自动写飞书。
6. **分享时留占位符**：给别人看的文档用 `{{USER_NAME}}` 等占位，不用个人真实信息。

—

## 十一、跑通检查清单

- [ ] Python + Flask 已装
- [ ] `app.py` 启动后 5173 能打开
- [ ] `@import` 主题 CSS 生效（背景变 {{THEME}} 风格）
- [ ] profile 模块能新增/编辑字段
- [ ] jdecide（如果选）能加公司、加岗位、一键复制 Prompt、看板渲染、学习清单正常
- [ ] 岗位决策顶部有「复制 Prompt / 自动 API」开关；没填密钥时 API 模式温和提示、不报错
- [ ] 重启前清理 5173 端口（PowerShell）
- [ ] 飞书 app_password 不在代码里
- [ ] API `api_key` 不在代码里、在 `data/config.json`（已 .gitignore）
- [ ] `data/*.json` 在 .gitignore

全部 ✅ 就交付完成。
