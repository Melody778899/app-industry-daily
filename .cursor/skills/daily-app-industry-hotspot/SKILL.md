---
name: daily-app-industry-hotspot
description: >-
  每日自动发送行业热点信息。当用户提到「每日自动发送行业热点信息」「App 行业日报」
  「app_industry_daily」或 Automation 定时任务引用本 Skill 时使用。检索昨日热门 App/小程序
  与 App 行业大事，生成 Markdown 日报并通过 deliver_attachments 交付。
---

# 每日自动发送行业热点信息

## 执行流程

严格按以下 7 步顺序执行，不可跳步。

### 步骤 1：计算昨天日期

- 以用户本地时区为准，计算「昨天」
- 格式化为 `YYYY-MM-DD`（用于文件名与搜索词）
- 同时准备中文日期如 `2026年6月9日`（用于补充搜索）

### 步骤 2：分批 WebSearch

读取 [reference.md](reference.md) 中的搜索矩阵，执行至少 **8 批** WebSearch：

- 热门 App/小程序：4 批
- 行业大事：4 批

每批搜索词必须包含昨天日期。可并行发起多批搜索以提高效率。若结果不足，按 reference.md 执行补充搜索。

### 步骤 3：提取与去重

合并所有搜索结果，按 [reference.md](reference.md) 去重规则处理：

- 每条保留：名称/事件、简介/影响、来源媒体名、来源 URL
- 无可靠来源 URL 的条目丢弃
- 记录实际收录条数

### 步骤 4：生成两个 TOP 10 榜单

**榜单 A — 昨日诞生的热门 App/小程序 TOP 10**

- 字段：排名、名称、类型（App/小程序）、简介、来源链接
- 目标 10 条；不足时在报告中说明实际条数

**榜单 B — 昨日 App 行业重点大事 TOP 10**

- 字段：排名、事件、影响、来源链接
- 目标 10 条；不足时在报告中说明实际条数

### 步骤 5：渲染模板

读取 [templates/app_industry_daily_template.md](../../../templates/app_industry_daily_template.md)，填充占位符：

| 占位符 | 说明 |
|--------|------|
| `{REPORT_DATE}` | 报告标题日期（今天） |
| `{YESTERDAY_DATE}` | 统计日期（昨天） |
| `{GENERATED_AT}` | 当前生成时间 ISO 或本地时间 |
| `{APP_ROWS}` | App 榜单表格行，每行格式见下方 |
| `{EVENT_ROWS}` | 大事榜单表格行 |
| `{APP_COUNT_NOTE}` | 不足 10 条时的说明，满 10 条留空 |
| `{EVENT_COUNT_NOTE}` | 同上 |
| `{SEARCH_BATCH_COUNT}` | 实际搜索批次数 |
| `{APP_COUNT}` | App 榜单实际条数 |
| `{EVENT_COUNT}` | 大事榜单实际条数 |

**表格行格式：**

```
| {rank} | {name} | {type} | {summary} | [{source_name}]({url}) |
```

```
| {rank} | {event} | {impact} | [{source_name}]({url}) |
```

### 步骤 6：保存文件

写入路径：

```
reports/app_industry_daily_{YYYY-MM-DD}.md
```

其中 `{YYYY-MM-DD}` 为**昨天**日期。

若文件已存在，覆盖写入并在文首 `>` 引用块中追加：`更新于 {GENERATED_AT}`。

保存后运行 `python3 scripts/build-viewer.py`，同步生成：
- `viewer/` 本地预览
- `share/` 可分享单文件站点（可上传 Netlify / 发邮件）
- `docs/` GitHub Pages 公网站点

### 步骤 7：deliver_attachments

生成文件后，**必须**在最终回复中完成交付：

1. 声明报告已生成，给出完整文件路径
2. 给出可分享地址：若已部署 GitHub Pages 则给出公网 URL；否则给出 `share/index.html` 或当期单文件路径
3. 简要列出两个榜单各前 3 条标题
4. 将生成的 Markdown 文件作为可交付附件呈现给用户（Automation 场景下确保写入 `reports/` 目录成功）

## 质量检查清单

执行完毕后自检：

- [ ] 文件名日期为昨天
- [ ] 两个榜单每条均有来源链接
- [ ] 无重复条目
- [ ] 未编造 URL
- [ ] deliver_attachments 已在回复中交付
