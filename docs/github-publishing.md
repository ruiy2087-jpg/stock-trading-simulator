# 炒股模拟器 GitHub 发布信息 / Stock Trading Simulator on GitHub

| 字段 / Field | 内容 / Value |
| --- | --- |
| 项目名称 / Project name | 炒股模拟器 / Stock Trading Simulator |
| 仓库名 / Repository | stock-trading-simulator |
| 简介 / Description | 炒股模拟器支持 A 股、港股和美股，可自行添加自选。真实行情支持自动更新和手动刷新，时效取决于数据源。三个市场各有 100 万当地货币虚拟资金。支持中英文，欢迎一起完善！<br>Paper trade CN, HK and US stocks. Add your own symbols. Real quotes refresh automatically and on demand, subject to provider delays. Start with 1M in virtual local currency per market. Bilingual UI. Contributions welcome! |
| 主题 / Topics | paper-trading, stock-simulator, stock-market, windows, python, webview2, bilingual |
| 版本标题 / Release title | 炒股模拟器 / Stock Trading Simulator v1.2.1 · Windows x64 |
| 许可证 / License | MIT |

## 发布前检查 / Before publishing

- 发布源码、中英文 README、构建脚本及依赖清单。个人自选、钱包和交易记录保存在本地 `data/wallet.sqlite3`。发布包从空账本开始，三个市场各有 100 万当地货币虚拟资金。<br>
  Publish the source, both READMEs, build scripts, and dependency list. Personal watchlists, wallets, and trades are stored locally in `data/wallet.sqlite3`. A fresh release starts with 1,000,000 in virtual local currency per market.
- 附上 Windows x64 ZIP 和 WebView2 SDK 许可声明。首次运行需要 64 位 Python 3.14、WebView2 Runtime 和网络。用全新目录验证启动、语言切换、初始余额和委托流程。<br>
  Attach the Windows x64 ZIP with the WebView2 SDK license notice. First launch requires 64-bit Python 3.14, WebView2 Runtime, and internet access. Use a clean directory to check startup, language switching, starting balances, and the order flow.
- 排除个人账户数据、行情缓存、第三方截图和原始视频。公开托管行情前核对数据供应方授权。<br>
  Exclude personal account data, quote caches, third-party screenshots, and source videos. Check data-provider permissions before hosting market data publicly. [港交所行情许可 / HKEX market data licensing](https://www.hkex.com.hk/Global/Exchange/FAQ/Market-Data?sc_lang=en) · [Yahoo 服务条款 / Yahoo terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)
- 项目源码采用 MIT 许可证，允许修改、再分发和商用，并要求保留版权与许可声明。<br>
  The source code uses the MIT License, which permits modification, redistribution, and commercial use with copyright and license notices preserved. [许可证 / License](../LICENSE)
