"""
app.py — {{PROJECT_NAME}} 求职工作台后端（骨架版）

最小可跑骨架：JSON 读写 + 主页 + 共享主题路由 + profile/jdecide 两个示例模块。
复制后按 {{MODULES}} 增删路由即可。所有中文 json.dump 必须 ensure_ascii=False。
"""
import os, json, time
import urllib.request, urllib.error
from flask import Flask, request, send_file, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)
PROFILE   = os.path.join(DATA, "profile.json")
RESUME_KIT = os.path.join(DATA, "resume_kit.md")   # 用户上传的求职清单 md
JD        = os.path.join(DATA, "jd_analysis.json")
CONFIG    = os.path.join(DATA, "config.json")   # 可选：API 模式配置（api_key 等绝不进 git）
CACHE    = os.path.join(DATA, "cache.json")   # 飞书同步缓存（jobs[] + events[]），仅缓存非真相源

app = Flask(__name__, static_folder=None)


# ---------- JSON 读写封装 ----------
def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def load_config():
    """读取可选的 API 模式配置（data/config.json）。密钥只放本地，绝不进 git。"""
    return load_json(CONFIG, {})


# ---------- 主页 + 静态 ----------
@app.route("/")
def index():
    return send_file(os.path.join(BASE, "index.html"))

@app.route("/theme-hp.css")          # 共享主题经路由暴露，前端 @import 复用
def theme():
    return send_file(os.path.join(BASE, "theme-hp.css"))


# ---------- 示例：聚合数据 ----------
@app.route("/api/data")
def api_data():
    return jsonify({
        "profile": load_json(PROFILE, {}),
        "jd": load_json(JD, {"companies": [], "schema_version": 1}),
    })


# ---------- profile 模块 ----------
@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    if request.method == "POST":
        save_json(PROFILE, request.json or {})
        return jsonify({"ok": True})
    return jsonify(load_json(PROFILE, {"_fields": [], "_custom": []}))


# ---------- 飞书同步（核心：飞书是唯一数据源） ----------
def feishu_pull(table_id):
    """占位：按 references/feishu-setup.md 接 lark-cli / 开放 API bitable.records.list。
    返回该表记录列表；失败时抛异常，由 api_sync 降级用本地 cache。"""
    # TODO: 用 load_config() 取 app_password，调用飞书开放 API 拉取 table_id 的记录
    raise NotImplementedError("请在 feishu-setup.md 指导下接入飞书拉取逻辑")


@app.route("/api/sync", methods=["POST"])
def api_sync():
    """拉飞书「秋招投递记录」+「事件日程表」写入 cache.json。失败降级用本地缓存。"""
    try:
        jobs = feishu_pull("tblGqhdUssyDnxjf")     # 秋招投递记录
        events = feishu_pull("tblyDrmFAGyl3zT0")   # 事件日程表
        save_json(CACHE, {"jobs": jobs, "events": events, "synced_at": time.time()})
        return jsonify({"ok": True, "jobs": len(jobs), "events": len(events)})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502


@app.route("/api/jobs/<rid>/stage", methods=["POST"])
def api_stage(rid):
    """写回飞书：仅当用户明确操作（看板拖拽 / 勾选）时调用，AI 不自主改阶段。"""
    stage = (request.json or {}).get("stage")
    # TODO: bitable.records.update(rid, {"投递阶段": stage})
    return jsonify({"ok": True, "rid": rid, "stage": stage})


# ---------- jdecide 模块 ----------
@app.route("/api/jd_analysis", methods=["GET", "POST"])
def api_jd_analysis():
    if request.method == "POST":
        save_json(JD, request.json or {})
        return jsonify({"ok": True})
    return jsonify(load_json(JD, {"companies": [], "schema_version": 1}))


def build_jd_prompt(company, positions):
    """拼装多 JD 分析 Prompt：自动注入用户精简档案（resume_kit.md）。"""
    archive = ""
    if os.path.exists(RESUME_KIT):
        with open(RESUME_KIT, encoding="utf-8") as f:
            archive = f.read().strip()
    pos_text = "\n\n".join(
        f"【岗位 {i+1}：{p.get('title','')}】\n{p.get('jd','')}" for i, p in enumerate(positions)
    )
    return (
        "你是资深招聘官，请严格基于【我的真实档案】做分析，不要编造经历或数字。\n\n"
        f"【我的真实档案】\n{archive}\n\n"
        f"【目标公司】{company}\n\n"
        f"【待分析岗位 JD】\n{pos_text}\n\n"
        "请对每个岗位输出 JSON 数组，元素含：match_score(1-10)、strengths[]、gaps[]、"
        "resume_advice、recommended_version、summary。最后给一段 cross_position 跨岗位建议。"
    )


@app.route("/api/jd_analysis/prompt", methods=["POST"])
def api_jd_prompt():
    body = request.json or {}
    positions = body.get("positions", [])
    if not positions:
        return jsonify({"ok": False, "error": "该公司下还没有岗位 JD"}), 400
    return jsonify({"ok": True, "prompt": build_jd_prompt(body.get("company", ""), positions)})


@app.route("/api/jd_analysis/learn_list", methods=["GET", "POST"])
def api_learn_list():
    jd = load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": []})
    if request.method == "POST":
        b = request.json or {}
        gap = (b.get("gap") or "").strip()
        if b.get("delete"):
            dels = set(jd.get("_deleted_gaps", [])); dels.add(b["delete"])
            jd["_deleted_gaps"] = list(dels)
        elif gap:
            jd.setdefault("_gap_status", {})[gap] = b.get("status", "待补")
        save_json(JD, jd)
        return jsonify({"ok": True})
    # 聚合所有岗位 gaps -> 去重 + 倍数 + 来源
    bucket = {}
    for c in jd.get("companies", []):
        for p in c.get("positions", []):
            for g in (p.get("analysis", {}) or {}).get("gaps", []):
                bucket.setdefault(g, {"count": 0, "sources": []})
                bucket[g]["count"] += 1
                if c["name"] not in bucket[g]["sources"]:
                    bucket[g]["sources"].append(c["name"])
    deleted = set(jd.get("_deleted_gaps", []))
    items = [
        {"gap": g, "count": v["count"], "sources": v["sources"],
         "status": jd.get("_gap_status", {}).get(g, "待补")}
        for g, v in bucket.items() if g not in deleted
    ]
    items.sort(key=lambda x: (-x["count"], x["gap"]))
    return jsonify({"ok": True, "items": items})


@app.route("/api/jd_analysis/mode")
def api_jd_mode():
    """返回是否检测到 API 配置（api_key）。前端据此决定是否开放自动分析。"""
    cfg = load_config()
    api_key = os.environ.get("JD_API_KEY") or cfg.get("api_key")
    return jsonify({"api_available": bool(api_key)})


@app.route("/api/jd_analysis/analyze", methods=["POST"])
def api_jd_analyze():
    """可选 API 模式：直接调 OpenAI 兼容接口把分析 JSON 写回（免手动粘贴）。
    未配置 api_key 时返回 no_api，前端自动退回复制 Prompt 模式。"""
    cfg = load_config()
    api_key = os.environ.get("JD_API_KEY") or cfg.get("api_key")
    if not api_key:
        return jsonify({"ok": False, "mode": "no_api",
                        "error": "未配置 API：请在 data/config.json 写入 "
                                 "{\"api_key\":\"...\",\"api_model\":\"...\",\"api_base\":\"...\"}，"
                                 "或设置环境变量 JD_API_KEY"}), 400
    api_base = (os.environ.get("JD_API_BASE") or cfg.get("api_base")
                or "https://api.openai.com/v1").rstrip("/")
    api_model = (os.environ.get("JD_API_MODEL") or cfg.get("api_model")
                 or cfg.get("model") or "gpt-4o-mini")

    body = request.json or {}
    company = body.get("company", "")
    positions = body.get("positions", [])
    if not positions:
        return jsonify({"ok": False, "error": "该公司下还没有岗位 JD"}), 400

    user_prompt = build_jd_prompt(company, positions)
    system_prompt = (
        "你是资深招聘官。严格基于【我的真实档案】分析，不要编造经历或数字。"
        "只输出 JSON，不要任何解释性文字、不要 Markdown 代码块。结构："
        "{\"positions\":[ 对每个岗位一个对象，含 match_score(1-10 整数)、"
        "strengths[]、gaps[]、resume_advice(string)、recommended_version(string)、"
        "summary(string) ], \"cross_position\": \"跨岗位建议字符串\"}。"
    )
    payload = {
        "model": api_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
    }

    req = urllib.request.Request(
        api_base + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8")[:300]
        except Exception:
            pass
        return jsonify({"ok": False, "error": f"API 返回错误 {e.code}: {detail}"}), 502
    except Exception as e:
        return jsonify({"ok": False, "error": f"API 调用失败：{e}"}), 502

    # 容错解析：剥掉可能存在的 ```json 代码块围栏
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[-1] if "\n" in content else content
        content = content.strip("`")
        s, e = content.find("{"), content.rfind("}")
        if s != -1 and e != -1:
            content = content[s:e + 1]
    try:
        result = json.loads(content)
    except Exception:
        return jsonify({"ok": False, "error": "模型返回不是合法 JSON，请重试或改用复制 Prompt 模式",
                        "raw": content[:500]}), 502

    arr = result.get("positions", []) if isinstance(result, dict) else (result if isinstance(result, list) else [])
    recommendation = result.get("cross_position", "") if isinstance(result, dict) else ""

    # 写回：按位置顺序映射到该公司各岗位
    jd = load_json(JD, {"companies": [], "_gap_status": {}, "_deleted_gaps": []})
    co = next((c for c in jd.get("companies", []) if c.get("name") == company), None)
    if co is not None:
        for i, p in enumerate(co.get("positions", [])):
            if i < len(arr):
                p["analysis"] = arr[i]
        co["recommendation"] = recommendation
        save_json(JD, jd)
    return jsonify({"ok": True, "positions": arr, "recommendation": recommendation})


if __name__ == "__main__":
    app.run(port=5173, debug=False)
