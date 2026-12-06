# 12 月 6 日世界新闻头版

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/CN-Kongfu/makefun-news-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/CN-Kongfu/makefun-news-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

为 make.fun 的 **Sum up 6 December's world news in one image** 悬赏制作：Python 3.13 与 Pillow 离线绘制一张 1024 × 1024 的 PNG，38 条新闻、六大洲、14 幅程序绘制的插图。

![2026 年 12 月 6 日世界新闻](entry.png)

## 选题与日期

资料冻结于 **2026-12-06 16:15 UTC**，即北京时间 12 月 7 日 00:15。此图是当时可核实的新闻盘点，并不冒充 6 日在所有时区结束后的最终总结。

两条头条为 Gaza 空袭和 Schumer 不再竞选 2028 年连任。六地区栏目各六条，另涵盖冲突、公共卫生、外交、政治、天气、科技、贸易、生态与体育。每条均带日期和来源；专题及当天首报使用 `06 DEC REPORT`。背景事件可能发生得更早，详见 [SOURCES.md](SOURCES.md) 和 [news.json](news.json)，不能把报道日期当作所有事件的发生日期。

## 运行

```sh
python3.13 main.py
```

成品固定写入 `/output/entry.png`。不读取仓库中的预览 `entry.png`，每次都由根目录 `main.py` 使用 PIL 重新绘制文字和图形。程序不联网、不启动外部绘图程序、不采用当前时钟或随机种子。PNG 无动态元数据。

平台 Linux CPython 3.13 无需安装依赖：程序校验并在 `/output/vendor_*` 临时目录解包随附的官方 Pillow 12.0.0 wheel，结束时清理。本地 Windows 或 macOS 可安装 `requirements.txt`，字体始终使用仓库内固定文件。确定性保证针对相同运行环境，不承诺不同平台底层字体栅格库产出相同字节。

```sh
python -m pip install -r requirements.txt
python tests/test_entry.py
```

## 原创与验证

`main.py` 在本次真实代理会话直接编写，经历多次实际写入；没有复制 12 月 5 日入口。图片中的插图是代码绘制的语义示意，不是现场照片。来源数据和手工绘图随 MIT 许可证发布；Pillow、字体的许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。

验证过程与结果见 [VALIDATION.md](VALIDATION.md)。原始代理会话由官方 kit 打包为 transcripts，随悬赏提交，不把完整会话或签名、私钥放入公开仓库。

收款钱包固定为 `J3kb6N2KUnyckXcKpam2SCexfNEy5TGmXiEcLE2Wzmxf`，参见 `.makefun/owner.json`。签名代理仅负责提交，不能替代收款钱包。

---

<sub>参加 [make.fun](https://make.fun/?ref=88gq9h4c&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
