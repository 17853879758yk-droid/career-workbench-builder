---
name: career-workbench-builder
description: |
  This skill should be used when a user wants to build a personal job-search /
  career cockpit workbench (求职工作台 / 秋招驾驶舱) — a local Flask backend plus a
  single-page web app that consolidates their resume, profile, experiences
  (STAR stories), application tracking, and multi-JD decision analysis into one
  private, runnable tool. It guides WorkBuddy to (1) first ask about
  personalization — visual theme/style, which AI model to use for JD analysis,
  what source materials the user has, and which modules to include; (2) scaffold
  a runnable project with a shared CSS theme and per-module JSON data; (3) avoid
  every pitfall the original builders hit (Windows shell quoting, stale
  dev-server ports, headless-screenshot 403s, layout overlaps, toggle-label
  bugs); and (4) emit a portable build-manual.md so the result can be
  replicated in any AI (GPT/Claude/豆包). Trigger on phrases like
  "做一个求职工作台", "搭个秋招驾驶舱", "帮我建个人求职系统", "复刻你的工作台",
  or when the user wants to share/replicate a career cockpit they saw.
agent_created: true
---

# Career Workbench Builder（求职工作台搭建器）

## Purpose

Turn a messy job-search process into one private, local, runnable web app. The
workbench keeps the user's resume, profile, experience stories, application
tracking, and JD-vs-resume decision analysis in one place — no cloud, no
subscription, fully customizable.

This skill makes that reproducible for anyone: it asks the right personalization
questions up front, scaffolds a working Flask + SPA project from bundled assets,
builds only the modules the user wants, dodges every known pitfall, and produces
a portable manual so the user can re-create or share it through any AI.

## When to use

- The user asks to build / scaffold / replicate a personal job-search workbench.
- The user wants to share "how I built my career cockpit" with a friend.
- The user is starting a fresh job hunt and wants one consolidated tracker.

Do **not** use this skill for: a one-off resume edit, a single cover letter, or
general career advice. Those are out of scope.

## Workflow

Execute the phases in order. Each phase is a hard gate — do not skip the
personalization questions, and do not skip the pitfall checklist.

### Phase 0 — Personalize (ask BEFORE building)

Use `AskUserQuestion` (or natural follow-up questions) to collect these four
dimensions. Leave nothing as a silent default; every answer changes the code.

1. **Visual theme / style.** Offer presets but allow free text:
   - Harry-Potter / Hogwarts parchment (the original: warm parchment bg,
     serif, house gold/red) — see `assets/theme-hp.css`
   - Minimal light / Notion-like
   - Dark dashboard / macOS-like
   - User-supplied palette
   Record the chosen theme as `{{THEME}}` and the accent colors.

2. **AI model for JD analysis.** Which model will the user paste the generated
   prompt into? Options: GPT (ChatGPT), Claude, Kimi/豆包/通义, or "just give me
   the prompt, I'll decide". This only affects the *prompt wording* and the
   one-click-copy button label; the workbench itself stays model-agnostic.
   Record as `{{AI_MODEL}}`.

3. **JD analysis MODE (copy-Prompt vs API).** How should the JD-decision module
   produce its analysis? Give three options and recommend the third:
   - **复制 Prompt（默认）**：后端拼好 Prompt，用户复制给自己的 AI，再把返回的
     JSON 粘回。零配置、不暴露密钥，最稳。
   - **自动调 API**：后端直接调 OpenAI 兼容接口把分析 JSON 写回（需填密钥）。
   - **两者都要（推荐）**：骨架同时内置两种，运行时用开关切换，**默认走复制
     Prompt**，用户想用 API 时自己填 `data/config.json` 的 `api_key` 即解锁。
   无论选哪个，生成的 app 都内置两种模式 + 运行时开关，让用户自己决定。
   记录为 `{{JD_MODE}}`。

4. **Source materials the user already has.** Ask what they can provide now
   (each becomes a data file or an upload slot):
   - A master resume / "求职清单" markdown → becomes `data/resume_kit.md`
   - A Feishu (飞书) multi-dimensional table of applications → enables the
     sync module (needs `app_password`)
   - Existing resume PDFs → resume library
   - Nothing yet → scaffold empty, fill later
   Record the list as `{{MATERIALS}}`.

4. **Module selection (preset + add/remove).** Present three presets, then let
   the user add/remove individual modules:
   - **极简 (Minimal):** Profile + Resume library + Application kanban
   - **标准 (Standard):** + Experience library (STAR) + JD decision board
   - **全功能 (Full):** + Calendar/schedule sync + Portfolio card + Home dashboard
   Individual modules (each can be toggled): `home`, `calendar`, `kanban`,
   `jobs`, `profile`, `resumes`, `jdecide` (JD decision). See
   `references/module-recipes.md` for what each needs.
   Record the final module set as `{{MODULES}}`.

Store all five as placeholders; inject them into every generated file. Never
hardcode the original builder's name (kk/杨珂), school, or HP theme unless the
user explicitly chose them.

### Phase 1 — Scaffold the project

Create this structure in the user's chosen working directory:

```
<project>/
├── app.py                 # Flask backend (start from assets/app_skeleton.py)
├── index.html             # single-page app (start from assets/index_skeleton.html)
├── theme-<name>.css       # shared theme (start from assets/theme-hp.css)
├── data/                  # all JSON + uploaded files live here, local only
│   ├── profile.json
│   ├── experiences.json
│   ├── resumes_index.json
│   └── jd_analysis.json   # only if jdecide module chosen
└── tools/                 # optional helper scripts (port-clean, screenshot)
```

Copy `assets/app_skeleton.py` → `app.py`, `assets/index_skeleton.html` →
`index.html`, and the chosen theme css → `theme-<name>.css`. Replace every
`{{...}}` placeholder (user name, theme colors, AI model label, module list)
with the Phase-0 answers. Read `references/architecture.md` for the Flask +
SPA pattern, the JSON read/write helpers, and the shared-theme route.

Only include nav buttons and `<section>` blocks for modules in `{{MODULES}}`.
Delete the others from both the nav and the JS switch.

### Phase 2 — Build each chosen module

For every module in `{{MODULES}}`, follow its recipe in
`references/module-recipes.md`. Each recipe lists: the data file schema, the
backend routes needed, the frontend section + JS, and any pitfalls specific to
that module. Build them one at a time and keep the server restartable.

The JD-decision module (`jdecide`) is the most valuable and the most
bug-prone — pay special attention to its collapse/toggle logic and the
decision-checkbox rendering described in the recipe and in
`references/pitfalls.md`.

### Phase 3 — Obey the pitfall checklist (MANDATORY)

Before starting the server and before declaring done, read
`references/pitfalls.md` and confirm every item is handled:
- Windows shell quoting / heredoc → prefer standalone `.py` scripts over inline
  bash for anything with Chinese or JSON.
- Stale dev-server port → kill old Flask on the chosen port (PowerShell
  `Stop-Process`) before each restart; old processes serve outdated routes.
- Headless screenshot 403 → Edge/Chrome must launch with
  `--remote-allow-origins=*`.
- Long-label overlap → use vertical (block) layout for wide fields, not a
  side-by-side grid.
- Toggle-label text bug → test that "收起/展开" and "展开详情/收起详情" buttons
  actually change state and label, including company blocks prefixed `bco-`.
- Double-checkbox illusion → a decision tick should be plain text next to a
  single native `<input type=checkbox>`, never an emoji (⬜/✅) that looks like a
  second box.
- Newest-first ordering → sort companies/items by `created_at` desc so newly
  added entries appear on top.

### Phase 4 — Run & verify

1. Kill any process on the chosen port (PowerShell).
2. Start `app.py` with the managed venv python.
3. `curl`/`urllib` GET `/` and the key `/api/*` routes; confirm 200 and correct
   JSON. Avoid `curl` with inline Chinese JSON on Windows — use a small Python
   `urllib` snippet instead.
4. Optionally capture a headless screenshot (Edge + `--remote-allow-origins=*`)
   to verify layout. See `tools/` pattern in pitfalls.md.
5. Report the local URL to the user.

### Phase 5 — Emit the portable manual

After the workbench runs, write `build-manual.md` into the project root. This
file lets the user (or a friend without WorkBuddy) replicate the workbench in
any AI. Base it on `references/build-manual.template.md` and
`references/pitfalls.md`:
- Copy `build-manual.template.md` → `<project>/build-manual.md`.
- Replace every `{{...}}` placeholder with the user's Phase-0 answers
  (`{{USER_NAME}}`, `{{THEME}}`, `{{AI_MODEL}}`, `{{JD_MODE}}`, `{{MATERIALS}}`,
  `{{MODULES}}`, `{{PRESET_CHOICE}}`).
- The template already bundles the step-by-step build prompt, the pitfall
  checklist, the alternatives section, and the build tips — so the friend can
  paste the result into GPT/Claude/豆包 and replicate the workbench verbatim.
Tell the user this manual is the shareable artifact for friends.

## Placeholder convention

Use double-brace tokens in all generated files and in the manual:
`{{USER_NAME}}`, `{{THEME}}`, `{{AI_MODEL}}`, `{{JD_MODE}}`, `{{MATERIALS}}`,
`{{MODULES}}`, `{{ACCENT_*}}`. During Phase 0 these are unresolved; during
Phase 1 they are replaced with the user's answers. In the portable manual they
stay as fill-ins for the next person.

## Presets reference

| Preset | Modules |
|--------|---------|
| 极简 Minimal | profile, resumes, kanban |
| 标准 Standard | + experiences, jdecide |
| 全功能 Full | + calendar, jobs, home |

The user may add/remove any module from this list.

## Resources

- `assets/app_skeleton.py` — minimal runnable Flask backend (JSON util + shared
  theme route + example `/api/data`). Copy and extend per chosen modules.
- `assets/index_skeleton.html` — single-page app shell: nav, section switching,
  shared-theme `@import`, and one complete example module (JD decision) to copy
  from. Replace `{{THEME}}` and trim modules.
- `assets/theme-hp.css` — the original Hogwarts parchment theme variables; use as
  `theme-<name>.css` or swap for the user's palette.
- `references/architecture.md` — Flask+SPA pattern, file tree, JSON schemas,
  route list, shared-theme route.
- `references/module-recipes.md` — per-module build recipe (schema, routes,
  frontend, pitfalls).
- `references/pitfalls.md` — the complete pitfall checklist + alternative
  approaches + build tips.
- `references/build-manual.template.md` — the portable build-manual template
  (with placeholders the user fills in and shares with friends).
