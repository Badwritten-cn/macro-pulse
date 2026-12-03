# 宏观经济大盘（Verified Macro Pulse）

不依赖本地 WorkBuddy、零 AI 生成数字的纯静态财经硬数据看板，由 GitHub Actions 定时抓取权威数据源并部署至 GitHub Pages。

## 防假消息设计

- **硬数据纯脚本直连**：所有价格、收益率、宏观数据均由 `scripts/fetch_macro_data.py` 从公开接口拉取，不经过大模型改写。
- **四级可信度标识**：
  - `✅ 官方一手`：直连官方机构接口（如美联储圣路易斯分行 FRED）。
  - `🟡 多源一致`：2 个独立来源交叉验证且偏差在容差阈值内（如标普500/纳指/上证/沪深300/恒指由腾讯+新浪互核，BTC 由 Kraken+CoinGecko 互核）。
  - `🔴 数据冲突`：双源偏差超阈值时显式标红并列双源数值，不静默择一。
  - `🟠 单源待核实`：仅单一免费源覆盖时如实标注，附原官方核对链接。
- **滞后告警**：快照超过 24 小时未刷新时，页面顶部自动弹出黄色滞后提醒。

## 本地预览

```bash
# 1. 更新最新数据（零第三方依赖，仅需 Python 3 + curl）
python3 apps/macro-dashboard/scripts/fetch_macro_data.py

# 2. 启动本地静态服务
python3 -m http.server 8780 --directory apps/macro-dashboard
```

浏览器打开 `http://localhost:8780` 即可查看。

## GitHub Actions 定时任务（不依赖 WorkBuddy）

工作流位于 `.github/workflows/macro-dashboard.yml`，每个工作日自动运行 3 次：

- **07:30 北京时间**（美股收盘后）
- **16:30 北京时间**（A股/港股收盘后）
- **22:30 北京时间**（欧盘/美盘初）

也支持在 GitHub Actions 页面点击 **Run workflow** 手动触发。

## GitHub Pages 发布说明

> 注意：`badwritten-skills` 当前为 **Private（私有）仓库**。GitHub 免费账号仅支持在 **Public（公开）仓库** 启用 GitHub Pages（GitHub Pro/Team 账号可在私有仓库启用）。
>
> 若未开通 GitHub Pro，建议像 `suzhou-anthem-web` 一样新建一个独立公开仓库（如 `Badwritten-cn/macro-pulse`），将 `apps/macro-dashboard/` 与 `.github/workflows/macro-dashboard.yml` 推送过去，并在仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，即可获得 `https://badwritten-cn.github.io/macro-pulse/` 永久访问地址。
