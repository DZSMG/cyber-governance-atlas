# 网络安全治理图谱（Cyber Governance Atlas）

[English](README.md) | **简体中文**

**美国上市公司如何披露网络安全治理？** 本项目分析 10-K 年报的 Item 1C 和 8-K 事件申报的 Item 1.05，比较谁牵头、如何向董事会通报，以及公司如何描述事件影响。所有比例均反映公开披露，不能据此评判实际安全能力。

### [打开交互报告 · v2.5](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh)

**由于图表尺寸较大，建议使用电脑浏览器打开，以获得更好的阅读和交互体验。** 无需安装软件，支持中英文和浅深两种主题。

![网络安全治理图谱首页（中文，浅色主题）](docs/img/homepage-zh.jpg)

## 主要发现

以 2026 年 12 月 4 日 iShares 罗素 3000 ETF 持仓中的 2,542 家公司为起点，三个披露年度共获得 6,948 份可用的 Item 1C。首图采用 2,433 家公司各自最新的一份可用文本，其中两家使用较早年度的申报。

- **谁牵头网络安全工作？** 1,162 家（47.8%）提到首席信息安全官（CISO），1,046 家（43.0%）由 CISO 牵头。规则为 792 家（32.6%）识别出单一管理上级。
- **多久向董事会通报一次？** 1,080 家（44.4%）披露至少每季度通报一次。
- **年报措辞有多大变化？** 2,369 对可比文本中，1,208 对（51.0%）的相似度超过 0.95。另有 64 家缺少可比文本。
- **事件重大性如何表述？** 35 条 Item 1.05 记录涉及 34 家发行人。每条记录的首份申报中，12 条称事件重大，6 条称财务影响重大。Cencora 的修订记录可回查首报。

## 用三个问题探索 v2.5

- **行业差异有多大？** [打开金融业热图](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh&hg=sp&hm=diff&hp=1&hs=financials&hf=has_ciso&dv=20261212-a897ea0#oversight)。标普 500 样本中，金融业有 67/73 家提到 CISO，组内整体为 379/488 家，相差 **14.1 个百分点**。固定单元格后可复制当前视图，少于 15 家的行业隐藏比例。
- **如何选择同行？** [查看微软对标](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh&co=MSFT&peer=auto#benchmark)。先比较同行业、同规模公司，再切到同行业全部规模。可展开完整核查项并回看 SEC 原文。
- **怎样核对建议中的数字？** [查看 R1-03 来源](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh#evidence-R1-03)。控制行业后，大型组识别出单一上级的比例比小型组高 **12.8 个百分点**（95% 区间为 5.3 至 19.7 个百分点）。11 条建议的 30 行基线可逐行核对并返回。

[六项发现](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh#conclusions) · [事件时间线](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh#incidents) · [减少动态效果](https://dzsmg.github.io/cyber-governance-atlas/?lang=zh&motion=reduce)

## 数据来源

[SEC EDGAR](https://www.sec.gov/edgar)（10-K、8-K 和 XBRL 标记；公开记录）、[iShares IWV 持仓](https://www.ishares.com/)（样本名单）、[Tiingo](https://www.tiingo.com/)（日价格，只以换算到 100 的指数展示）、由浏览器加载的 [TradingView](https://www.tradingview.com/) 组件、用于识别公司的 logo，以及简短引用的新闻和政府来源（均在引用处附链接）。logo 属于其所有者的商标；Tiingo 和 TradingView 的数据遵守各自条款，原始价格不公开发布。

## 方法与局限

Python 抽取申报章节并按 24 项规则编码。原始规则评估使用 150 份单人标注的申报，其中 100 份用于开发，50 份用于留出测试。16 项可用于结论，7 项需谨慎解读，1 项停止报告。三年平衡面板覆盖 2,146 家公司。后两个披露年度的 XBRL 重大性标签有 4,441 份有效申报，其中 194 份（4.4%）为是。

**结果仍属暂定。** 876 家公司的汇报关系待复核，对标页已提示并提供申报原文入口。尚未测量标注者之间的一致性。规则未命中可能与措辞或抽取有关，披露覆盖度不能证明实际安全水平。

Item 1.05 未覆盖全部网络安全披露。对 Item 8.01 和 7.01 的独立复核另识别出 128 家公司的 344 份申报，其中包括后续披露，不能直接加到案例数上。股价仅供了解背景。

## 在本地构建发布版

GitHub Actions 从仓库中的 `web/` 构建 D3 静态网页。安装 Python 3 后，在仓库根目录执行下列命令。构建会替换指定的输出目录，请使用新的目录。

```bash
python scripts/build_pages_site.py --out _site
python scripts/prepublish_check.py _site
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

打开[本地报告](http://127.0.0.1:8765/?lang=zh)。构建网页无需重新采集数据或提供密钥，D3 和字体仍需联网。运行 `python scripts/build_pages_site.py --single report.html` 可将样式、脚本和数据嵌入单页。复算研究结果还需要仓库外的原文和中间表。

## 反馈

欢迎指出错误（数字错误、链接失效、对申报的误读）。见 [CONTRIBUTING.md](CONTRIBUTING.md)，或提交 issue。作者：[@DZSMG](https://github.com/DZSMG)。

## 许可证

代码和原创内容以 [MIT 许可证](LICENSE) 发布。MIT 许可证**不**涵盖第三方材料，它们遵守各自的条款：SEC 申报及引用的原文、Tiingo 数据和 TradingView 组件、新闻报道，以及公司名称和 logo（属于其所有者的商标）。

## 免责声明

- **仅用于教育和作品展示，不构成投资建议。** 本项目不建议买入、卖出或持有任何证券。
- **不做预测。** 本项目不预测任何未来股价或公司业绩。历史股价表现不代表未来。
- **只描述，不推断因果。** 事件页和股价图只描述每次披露前后发生了什么，不表示披露导致了股价变动。
- **数据来自公开信息，可能有误。** 数据可能存在错误、遗漏或延迟，规则编码也可能出错。使用任何数字前，请自行核对原始申报。
- **不是专业意见。** 本项目的内容不构成法律、合规、会计或咨询意见。
- **商标。** 公司名称和 logo 属于各自所有者，仅用于识别公司。本项目与所展示的任何公司或数据提供方均无隶属关系，也未获得其赞助或背书。
