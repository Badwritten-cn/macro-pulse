# 宏观经济大盘 · Verified Macro Pulse

> **在线访问**：https://badwritten-cn.github.io/macro-pulse/  
> **自动运行状态**：https://github.com/Badwritten-cn/macro-pulse/actions

不依赖本机开机与 WorkBuddy、零 AI 生成数字的纯静态财经硬数据看板。由 GitHub Actions 云端定时抓取权威数据源、执行双源交叉校验，并自动部署至 GitHub Pages。

---

## 核心功能

1. **硬数据大盘（27 项指标，红涨绿跌）**
   - 覆盖全球股指（A 股/港股/美股/VIX）、黄金与大宗商品（现货金/期金/WTI/布伦特/铜/BTC）、汇率（USDCNH/DXY）、美债收益率曲线（10Y/2Y/TIPS/利差/通胀预期）及中国宏观（LPR/CPI/PMI/M2/GDP）。
   - **四级可信度标识**：
     - `✅ 官方一手`：直连官方机构接口（如美联储圣路易斯分行 FRED）。
     - `🟡 多源一致`：2 个独立来源交叉验证且偏差在容差阈值内。
     - `🔴 数据冲突`：双源偏差超阈值时显式标红并列双源数值，不静默择一。
     - `🟠 单源待核实`：仅单一免费源覆盖时如实标注，附官方核对入口。
2. **📚 每日一课 · 货币金融学**
   - 每日自动轮换一个核心货币金融学专题，按 **【点】核心概念 → 【线】市场传导链 → 【面】结合今日实测盘面** 展开。
   - 所有数字全部动态注入当日已验证硬数据，并自动关联当日匹配到的官方公告原文，支持翻页浏览全部专题。
3. **🏛️ 官方一手公告与权威要情**
   - 严格白名单直连：中国人民银行（PBOC）、国家统计局（NBS）、美联储货币政策 RSS、美国联邦公报（BIS 出口管制 / USTR 关税贸易 API）、CNBC 全球宏观 RSS。
   - 拒绝自媒体、股吧与无出处传闻，每条附原文直链。
4. **📅 官方经济日历**
   - 自动展示未来 30 天国家统计局、央行、美国劳工统计局的确定性官方发布窗口。

---

## 日常使用与更新指南

### 1. 日常自动更新（无需操作）
- 工作流配置在 [`.github/workflows/deploy.yml`](./.github/workflows/deploy.yml)，**完全脱离本机与 WorkBuddy**。
- 每个工作日北京时间 **07:30**（美股收盘后）、**16:30**（A 股/港股收盘后）、**22:30**（欧盘/美盘初）自动执行：
  1. 拉取最新行情、宏观数据与官方公告；
  2. 生成当日「每日一课」与 `data/latest.json`、`data/history/YYYY-MM-DD.json`；
  3. 自动 commit 快照并部署至 GitHub Pages。

### 2. 盘中手动刷新数据
- **网页端**：打开 [Actions 页面](https://github.com/Badwritten-cn/macro-pulse/actions) → 选择 `Fetch Macro Data & Deploy GitHub Pages` → 点击右侧 **`Run workflow`**，约 30 秒后生效。
- **命令行**：
  ```bash
  gh workflow run deploy.yml -R Badwritten-cn/macro-pulse
  ```
- **提示**：若刷新后页面仍显示旧版，按 `Cmd + Shift + R`（Windows 为 `Ctrl + Shift + R`）强制忽略 GitHub Pages 静态缓存。

### 3. 本地预览与二次开发

```bash
# 1. 拉取最新数据（零第三方依赖，仅需 Python 3 + curl）
python3 scripts/fetch_macro_data.py

# 2. 启动本地静态服务
python3 -m http.server 8780
```
浏览器打开 `http://localhost:8780` 即可预览。

#### 代码目录说明
| 文件 | 用途 |
|---|---|
| `scripts/fetch_macro_data.py` | 硬数据抓取、双源交叉校验、经济日历与汇总输出 |
| `scripts/fetch_news.py` | 官方一手公告与权威媒体白名单抓取 |
| `scripts/daily_lesson.py` | 「每日一课 · 货币金融学」专题库与实时盘面动态注入 |
| `index.html` / `styles.css` / `app.js` | 静态前端页面与交互（无构建步骤） |
| `.github/workflows/deploy.yml` | GitHub Actions 定时抓取与 GitHub Pages 自动部署 |

#### 修改代码后同步上线
由于云端机器人每个工作日会自动 commit `data/` 下的最新快照，本地修改代码推送前请先 rebase：
```bash
git add .
git commit -m "feat: 你的修改说明"
git pull --rebase origin main
git push origin main
```
推送到 `main` 后约 30 秒会自动触发重新部署。

### 4. 异常排查
- **顶部出现黄色“数据已滞后超过 24 小时”横幅**：前往 [Actions 页面](https://github.com/Badwritten-cn/macro-pulse/actions) 查看最近一次运行日志，排查是否因外部免费接口临时超时或改版所致。
- **卡片出现 `🔴 数据冲突`**：属于正常风控提示（例如期货实时价与 FRED 现货收盘存在时点差），点击卡片底部的双源链接即可核对。
