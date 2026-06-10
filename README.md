# App 行业日报自动化

每日自动检索昨日 App/小程序热点与 App 行业大事，生成 Markdown 日报并交付。

## 目录结构

```
.cursor/skills/daily-app-industry-hotspot/  # Agent Skill
templates/app_industry_daily_template.md     # 日报模板
reports/                                     # 生成的日报输出目录
```

## 手动触发

在 Cursor Agent 中说：

```
执行每日行业热点 Skill
```

或：

```
按照「每日自动发送行业热点信息」技能生成昨日 App 行业日报
```

## Cursor Automation 配置

项目已预填 Automation 草稿，见 [`automation/app-industry-daily-prefill.json`](automation/app-industry-daily-prefill.json)。

在 **Agents Window** 中创建 Automation（或导入上述 JSON 草稿）：

| 字段 | 值 |
|------|-----|
| 名称 | App 行业日报每日推送 |
| 描述 | 每日自动检索昨日 App/小程序热点与行业大事，生成 Markdown 日报并交付 |
| 触发器 | Cron：`0 9 * * *`（每天 09:00，可在编辑器中按本地时区调整） |
| 工具 | 启用 WebSearch |
| gitConfig | 配置本仓库 repo + branch，供 Cloud Agent checkout |

### Automation Prompt（复制到编辑器）

```
按照项目 Skill「daily-app-industry-hotspot / 每日自动发送行业热点信息」执行：
1. 计算昨天日期，分批 WebSearch 全网信息
2. 提取去重，生成「昨日热门 App/小程序 TOP 10」与「昨日 App 行业重点大事 TOP 10」，每条附来源链接
3. 按模板保存为 reports/app_industry_daily_{YYYY-MM-DD}.md
4. 通过 deliver_attachments 将报告交付给用户
```

## 输出文件命名

```
reports/app_industry_daily_{YYYY-MM-DD}.md
```

其中日期为**昨天**。
