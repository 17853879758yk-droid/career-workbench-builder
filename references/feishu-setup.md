# 飞书设定与联通（feishu-setup）

> 本文件定义工作台与飞书多维表格的联通方式。**飞书是唯一数据源**，本地文件只当缓存。

## 1. Base 与表

- **Base 链接**：`{{FEISHU_BASE}}`（用户例：`https://mcnub3467mno.feishu.cn/base/RZ4obUlF6azBAJsAlsucnpZGn2e`）
- 表（依据 `table-schema.md`）：
  - `秋招投递记录`（`tblGqhdUssyDnxjf`）：岗位库 + 投递进度（核心）
  - `事件日程表`（`tblyDrmFAGyl3zT0`）：测评 / 笔试 / 面试日程
  - `数据源`：信息源清单
  - `简历库`：三版简历母本及附件
  - `面试记录`：预留，暂不使用

## 2. 认证（app_password / lark-cli）

- 用飞书多维表格的 **app_password**（或开放平台 app_id/app_secret）做服务端读取。
- 推荐走 `lark-cli`（飞书官方命令行）或开放 API（`open.feishu.cn`）的 bitable 接口。
- **红线**：`app_password` 由你本人提供，仅存本地配置 / 环境变量，**绝不进 git、不进分享文档、不写前端、不外传任何第三方**。
- 本地配置示例（`data/config.json`，已被 .gitignore 忽略）：
  ```json
  { "feishu_app_password": "xxx", "feishu_base": "{{FEISHU_BASE}}" }
  ```

## 3. 读取 / 同步

- 启动自动同步一次；前端左上「同步飞书」按钮强制刷新。
- 后端 `GET /api/sync`：拉「秋招投递记录」+「事件日程表」→ 写本地 `cache.json`（仅缓存）。
- sync 实现占位（在 `assets/app_skeleton.py`）：
  ```python
  def feishu_pull(table_id):
      # 调用 lark-cli / open api bitable.records.list
      # 返回记录列表；失败抛异常由上层降级
      ...
  @app.route("/api/sync")
  def api_sync():
      try:
          jobs = feishu_pull("tblGqhdUssyDnxjf")
          events = feishu_pull("tblyDrmFAGyl3zT0")
          save_json(CACHE, {"jobs": jobs, "events": events, "synced_at": time.time()})
          return jsonify({"ok": True, "jobs": len(jobs), "events": len(events)})
      except Exception as e:
          return jsonify({"ok": False, "error": str(e)}), 502
  ```

## 4. 写回

- 看板拖拽改阶段 → `POST /api/jobs/<record_id>/stage` → 调 `lark-cli` / open api `bitable.records.update` 写回飞书对应行。
- **铁律**：「投递阶段」「最终结果」只能等用户明确指令才改（见 `agent-prompt.md` 铁律 2）。工作台 UI 的「我决定投」勾选、阶段拖拽属于用户明确操作，可写回；但 AI 自主改阶段不可。

## 5. 事件来源定时整理（邮件 → 事件日程表，需你授权）

- 每日 07:30 定时整理：从 QQ 邮箱提取招聘 / 测评 / 面试邮件 → 写入飞书事件日程表（状态先 `待确认`；需你授权开启）。
- 用户回复确认后才改 `已确认`；拿不准的邮件列入存疑清单，不写入。

## 6. 隐私边界（不可妥协）

| 数据 | 存哪 | 说明 |
|---|---|---|
| 岗位 / 投递 / 日程 | **飞书** | 唯一真相源，可跨设备 |
| 个人档案、简历母版 PDF | **本机 `data/`** | 仅本地，不上飞书、不上公网 |
| `app_password` | 本机配置 / 环境变量 | 不进 git、不进文档 |

## 7. 降级方案

- 飞书拉取失败 / 离线：用本地 `cache.json` 渲染，UI 标注「离线缓存，最后同步时间」。
- 同步失败要有降级（用本地 cache），不让整个工作台白屏。
- 不同厂商 base 差异：Notion / 语雀 / Airtable 可替换 sync 模块，纯本地 JSON 仅为兜底。

## 8. 权威 prompt 出处

- 飞书求职信息搜集 prompt 原文：`https://mcnub3467mno.feishu.cn/docx/XDNGdCLe9o1E6FxS6QMcP5EXn6b`
- 其 operative 版本固化在 `references/agent-prompt.md`（已含目标 / 铁律 / 方向判定 / 录入 / 链接降级 / 内推 / 拆分 / 状态下一步 / 输出格式）。
