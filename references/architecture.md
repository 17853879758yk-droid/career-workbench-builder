# Architecture — 求职工作台

## 总体架构

一个**纯本地**、**零依赖云服务**的求职驾驶舱。三件套：

1. **Flask 后端** (`app.py`)：只做 JSON 读写 + 静态文件服务 + 可选的飞书同步。
2. **单页应用** (`index.html`)：所有 UI 在一个 HTML 里，CSS/JS 内联，靠 nav 切换 `<section>`。
3. **JSON 数据** (`data/*.json`)：每个人的档案/经历/投递/JD 分析都是独立 JSON，存在本机。

关键设计：**共享主题**。主题变量抽到独立 `theme-<name>.css`，前后端（工作台 + 未来作品集卡片）都 `@import` 它，改主题只改一处。

## 文件树

```
<project>/
├── app.py                 # Flask 后端
├── index.html             # 单页 app（内联 CSS/JS）
├── theme-hp.css           # 共享主题（变量集中处）
├── data/                  # 全部个人数据，本机私有
│   ├── profile.json       # 基本信息 + 自定义字段
│   ├── experiences.json   # STAR 故事卡 + Q&A + 能力雷达
│   ├── resumes_index.json # 简历索引（文件名 + 标签）
│   ├── resumes/           # 上传的简历 PDF/MD
│   ├── jd_analysis.json   # 多 JD 对比 + 决策 + 学习清单（jdecide 模块）
│   └── cache.json         # 飞书同步缓存（如有 sync 模块）
└── tools/                 # 辅助脚本：清端口 / 截图验证
```

## Flask 后端模式

```python
import os, json
from flask import Flask, request, send_file, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)
app = Flask(__name__, static_folder=None)   # 关键：关掉默认 static，手动路由

# --- JSON 读写封装（务必 ensure_ascii=False，中文才不转义）---
def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

# --- 主页 + 静态 ---
@app.route("/")
def index():
    return send_file(os.path.join(BASE, "index.html"))

@app.route("/theme-hp.css")          # 共享主题通过路由暴露
def theme():
    return send_file(os.path.join(BASE, "theme-hp.css"))

# --- 示例数据接口 ---
@app.route("/api/data")
def api_data():
    return jsonify({"profile": load_json(PROFILE, {}), ...})
```

要点：
- `static_folder=None`：避免和手动路由冲突。
- 所有 `json.dump(..., ensure_ascii=False)`：中文不变成 `\uXXXX`。
- 每个模块一对 GET/POST 路由，读写对应 JSON。

## 前端单页模式

```html
<nav id="nav">
  <button data-s="home" class="active">🏰 首页</button>
  <button data-s="profile">📖 档案</button>
  <button data-s="jdecide">🎯 岗位决策</button>
  <!-- 只保留 {{MODULES}} 里选中的 -->
</nav>

<section class="section active panel" id="sec-home">…</section>
<section class="section panel" id="sec-profile">…</section>
<section class="section panel" id="sec-jdecide">…</section>

<style>
  @import url('/theme-hp.css');   /* 共享主题 */
  /* 其余组件样式写这里 */
</style>

<script>
document.querySelectorAll("#nav button").forEach(b=>{
  b.onclick=()=>{
    document.querySelectorAll("#nav button").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    const t=b.dataset.s;
    document.querySelectorAll(".section").forEach(s=>s.classList.remove("active"));
    document.getElementById("sec-"+t).classList.add("active");
    if(t==="jdecide") renderJDBoard();
  };
});
</script>
```

- 切换靠 `.active` 类显隐 `<section>`。
- **URL 深链**：解析 `?tab=xxx&jt=yyy`，页面加载后自动激活对应 section/subtab，方便截图与分享。
- 数据交互统一 `fetch("/api/...")` → `JSON.parse` → 重渲染对应区块。

## 数据结构 Schema

### profile.json
```json
{
  "_fields": [ {"id":"f1","label":"姓名","value":"","type":"text"} ],
  "_custom": [ {"id":"c1","label":"自定义项","value":""} ]
}
```
内置字段 + 用户自定义字段分离，方便后续扩。

### experiences.json
```json
{
  "items": [ {"id":"e1","title":"","role":"","star":{"s":"","t":"","a":"","r":""},"qa":[{"q":"","a":""}]} ],
  "radar": [ {"axis":"需求拆解","score":8} ],
  "schema_version": 1
}
```

### resumes_index.json
```json
[ {"id":"r1","name":"AI产品版","kind":"AI PM","file":"resumes/ai_pm.pdf","text":""} ]
```

### jd_analysis.json（jdecide 模块）
```json
{
  "companies": [
    {
      "id":"c1","name":"{{COMPANY}}","note":"","created_at": 1690000000,
      "positions":[
        {"id":"p1","title":"","jd":"","decided":false,
         "analysis":{"match_score":9,"strengths":[],"gaps":[],"resume_advice":"","recommended_version":"","summary":""}}
      ],
      "recommendation":""
    }
  ],
  "_gap_status": {"某能力缺口":"待补"},
  "_deleted_gaps": ["已删除的缺口文本"],
  "_schema_version": 1
}
```
`created_at` 用于**最新在上**排序（见 pitfalls）。

## 路由清单（按模块）

| 模块 | 路由 |
|------|------|
| 基础 | `/`, `/theme-*.css`, `/api/data` |
| profile | `/api/profile` GET/POST |
| experiences | `/api/experiences` GET/POST/DELETE, `/api/experiences/radar` POST |
| resumes | `/api/resumes` GET/POST/DELETE, `/api/resumes/upload` POST, `/api/resumes/file/<path>` |
| jdecide | `/api/jd_analysis` GET/POST, `/api/jd_analysis/prompt` POST, `/api/jd_analysis/learn_list` GET/POST, `/api/jd_analysis/mode` GET, `/api/jd_analysis/analyze` POST（可选 API 模式） |
| sync(可选) | `/api/sync` POST, `/api/jobs/<rid>/stage` POST |

## 共享主题路由为什么重要

作品集展示卡、未来任何子页面都要和主工作台同款视觉。把配色/字体/阴影抽成
`theme-*.css` 并通过 `/theme-*.css` 路由暴露，子页面用 `@import url('/theme-*.css')`
即可复用。改主题只改这一个文件，全站同步。
