# 炒股模拟器

[English](README.en.md)

炒股模拟器是一个支持 A 股、港股和美股的 Windows 本地模拟交易应用。你可以自行添加股票到自选，查看真实市场行情和图表，使用模拟资金下单。行情支持自动更新和手动刷新，时效取决于数据源。界面支持中文和英文。

欢迎提交问题、建议或代码，一起完善炒股模拟器。

## 账户和初始资金

每个新建本地账本自动生成三个独立钱包。A 股初始资金为 **1,000,000 CNY**，港股为 **1,000,000 HKD**，美股为 **1,000,000 USD**。自选、委托、持仓和资金流水保存在本机的 data/wallet.sqlite3。每份安装目录使用自己的账本，共用同一个目录的应用窗口读取同一份账本。

## 安装和运行

需要 Windows x64、64 位 Python 3.14（安装时可使用 py 启动器）以及 Microsoft Edge WebView2 Runtime。开发版已在 Windows 11 x64 上测试。

1. 使用含 desktop/bin/TradeTerminal.exe 和对应 WebView2 SDK DLL 的 Windows 发布包，或在项目根目录用 PowerShell 7 运行下方构建命令生成它们。
2. 在项目根目录双击 launch.cmd。首次运行会创建 Python 虚拟环境并安装依赖。可通过 desktop/bin/TradeTerminal.exe 在本机建立桌面快捷方式。
3. 右上角点 **English** 切换到英文，点 **中文** 切回。窗口会记住上次选择，证券名称沿用行情源提供的名称。

~~~powershell
pwsh -NoProfile -File .\desktop\build.ps1
~~~

本地浏览器入口是 [http://127.0.0.1:8740/](http://127.0.0.1:8740/)。关闭程序窗口后，本地服务仍会处理已提交的模拟委托。

## 开始使用

1. 从顶部选择 A 股、港股或美股，进入相应的钱包和自选列表。
2. 搜索证券名称或代码，点星标维护该市场的自选。中央显示分时、5 分钟、日 K 和周 K，右侧在盘口与市场成交明细之间切换。
3. 在右侧选择方向和委托类型，输入价格与数量并确认。在全部委托中可以撤销待成交部分。休市时可预挂下一交易日的限价单。
   也可以在「当前持仓」点该证券的「卖出」，直接填写限价卖出委托。可卖数量为零时按钮不可用。
4. 点击右上角的「钱包与流水」，查看现金余额、可用资金、委托冻结、待交收和已实现盈亏。账户、自选和交易记录保存在 data/wallet.sqlite3。
5. 点击右上角的「刷新行情」可以主动重新取当前市场的报价、图表并更新钱包。界面保留已输入的委托价格与数量。

## 行情和模拟成交

- 报价用腾讯证券。A 股及港股 K 线以东方财富为主，美股 K 线以 Yahoo Finance 为主。K 线可使用备用数据源。成交明细以东方财富为主，部分 A 股由腾讯证券补充。美股最优买卖报价来自 Nasdaq。界面显示来源和报价更新时间。
- 港股每手股数、适用印花税以及价格档位类别取自港交所的证券名单。交易时段由 exchange-calendars 提供常规交易日历，并按各地连续交易时段处理。 [港交所证券名单](https://www.hkex.com.hk/services/trading/securities/securities-lists?sc_lang=en) · [港股交易时间](https://www.hkex.com.hk/en/Services/Trading-hours-and-Severe-Weather-Arrangements/Trading-Hours/Securities-Market?sc_lang=en) · [NYSE 日历](https://www.nyse.com/trade/hours-calendars)
- 成交根据下单后收到的市场成交价格、数量或最优买卖盘估算。同一笔已使用的市场数据保存在本地，成交记录显示使用的价格来源。保护市价单依据近期报价设置价格保护，剩余部分约 18 秒后撤销。报价过期且缺少新数据时，限价委托继续等待，直至撤单或到期。
- A 股根据证券规则处理交易单位、报价最小变动和可卖数量。港股用港币柜台，按 T+2 显示待交收。美股采用现金账户设定，卖出款在下一交易日计入可用资金。 [上交所交易规则](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml) · [深交所交易规则](https://www.szse.cn/lawrules/rule/allrules/bussiness/t20260424_620190.html) · [北交所交易规则](https://www.bse.cn/jygl_list/200028217.html) · [港股交收规则](https://www.hkex.com.hk/services/settlement-and-depository/settlement?sc_lang=en) · [美股交收规则](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-to-know)
- 手续费按内置的模拟券商费率计算。A 股和港股采用万三佣金，分别以 5 元和 3 港元为最低佣金。美股按零佣金方案，卖出时计入模拟监管费用。港股股票税费根据证券名单和费率计算。 [港交所交易收费](https://www.hkex.com.hk/services/rules-and-forms-and-fees/fees/securities-%28hong-kong%29/trading/transaction?sc_lang=en) · [中国财政部印花税公告](https://www.mof.gov.cn/jrttts/202308/t20230828_3904235.htm) · [SEC 交易费公告](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2)

公开源的盘口深度和成交明细覆盖因市场、标的、交易时段及网络状况而异。软件目前覆盖公开源能查到、交易参数可核实的股票和 ETF，以常规连续交易为主。面向实盘的全深度数据、真实委托排队、集合竞价、美股盘前盘后、融资融券和公司行动入账需要额外数据或规则支持。虚拟委托与交收只在本地账本处理。

## 数据和发布

项目源代码采用 [MIT 许可证](LICENSE)。

本项目用于学习和模拟交易。第三方报价、K 线、盘口和证券参考数据的使用与再分发受各供应方条款约束。准备公开发布或托管行情前，请确认适用的数据权限。 [港交所行情许可](https://www.hkex.com.hk/Global/Exchange/FAQ/Market-Data?sc_lang=en) · [Yahoo 服务条款](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)
