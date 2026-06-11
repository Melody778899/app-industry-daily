# App 行业日报自动化

每日自动检索昨日 App/小程序热点与 App 行业大事，生成 Markdown 日报并交付。

## 目录结构

```
.cursor/skills/daily-app-industry-hotspot/  # Agent Skill
templates/app_industry_daily_template.md     # 日报模板
reports/                                     # 生成的日报输出目录
viewer/                                      # 浏览器预览页（由脚本自动生成）
scripts/build-viewer.py                      # Markdown → HTML 转换脚本
```

## 在浏览器中浏览

生成或更新日报后，运行：

```bash
python3 scripts/build-viewer.py
```

### 方式一：本地预览（仅自己看）

打开 [`viewer/index.html`](viewer/index.html)

### 方式二：分享给他人（推荐）

运行脚本后会生成 [`share/`](share/) 目录，有三种分享方式：

**A. 公网链接（GitHub Pages，最方便）**

1. 将仓库推送到 GitHub
2. 进入仓库 **Settings → Pages → Build and deployment**
3. Source 选择 **GitHub Actions**（项目已包含自动部署 workflow）
4. push 到 `main` 分支后，几分钟后即可通过公网访问：

   `https://<你的用户名>.github.io/<仓库名>/`

**B. 上传静态托管（无需 GitHub）**

将 `share/` 整个文件夹拖到 [Netlify Drop](https://app.netlify.com/drop) 或 [Surge](https://surge.sh)，即可获得一个可分享的 `https://xxx.netlify.app` 链接。

**C. 发送单文件**

将 `share/app_industry_daily_YYYY-MM-DD.html` 通过微信 / 邮件发给对方，对方用浏览器打开即可阅读（样式已内嵌，不依赖其他文件）。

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
