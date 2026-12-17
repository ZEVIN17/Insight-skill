![Insight · 洞见](assets/banner.jpg)

# 洞见 · Insight

简体中文 · [English](README_EN.md) · [快速开始](#在自己的项目里试试) · [安装包 v4.0.1](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) · [MIT](LICENSE)

> 不识庐山真面目，只缘身在此山中。<br>
> —— 苏轼《题西林壁》

Insight 是一个只读的 Agent Skill，设计初衷是帮你发现项目里容易忽略的内在联系，从历史中沉淀新的洞见。它会仔细翻阅已有的设计稿、日志、数据和反馈等等，对照当初的目标，看最近的改动究竟解决了什么，又还有哪些板块值得进一步推进。遇到你反复纠结修改的难题，它还会主动查找那些你可能未曾了解，却又和当前问题息息相关领域的最佳实践，详细说明哪些经验可以借用，哪些成果可以参考。

如果你已经想到了一个办法，却不知道别人怎么称呼它，Insight 也会帮你找到专业术语、相近概念和可以接着读的原始资料。

希望 Insight 能为你提供新的源头活水，助力你才思泉涌。

## 先看一个例子

**项目卡住时，先问「我们漏看了哪条证据？」** 在[显微成像模拟案例](examples/microscopy/)里，从 8 帧叠到 64 帧还是只有一个宽峰；真正补上采样空隙的，却是被剔除的 16 帧。[直接看结果图](examples/figures/microscopy-zh.png)，或[安装后自己试](#在自己的项目里试试)。

```text
$insight 只看 examples/microscopy 的本地资料。继续加拍值得吗？请指出一条容易被忽略的记录，以及它能和不能证明什么。
```

试用时请在仓库根目录打开 Agent；安装 ZIP 不含示例，也可以把[案例说明](examples/microscopy/README.md)和[采集记录](examples/microscopy/profiles.csv)下载到工作目录的 `examples/microscopy/`。

在 Claude Code 中用 `/insight`。运行前可先读[技能说明](insight/SKILL.md)。

## 退一步，能看见什么？

以下两个案例使用模拟数据。你可以展开图表，也可以打开[显微成像](examples/microscopy/)或[单车调度](examples/bikeshare/)项目，自己问一次 Insight。

### 科研 · 显微镜下分不开的两条线，哈勃望远镜能帮上什么忙？

实验室在校准一套测量微细线距的光学系统。标定片上明明有两条平行亮线，显微镜拍出的亮度曲线却只有一个宽峰。研究人员从叠加 8 帧试到 64 帧，还是分不开。

Insight 在[采集记录](examples/microscopy/profiles.csv)里找到了被剔除的 16 帧。它们都横向错开了约半个像素。为哈勃望远镜开发的 [Drizzle 算法](https://github.com/spacetelescope/drizzle)恰好利用这种错位，把多次曝光的读数放到更细的网格上。

Insight 借用这个思路，把读数放回各自的采样位置。**那 16 帧恰好测到了两个像素中心之间的亮度。** 中间比两侧的平均值低了 20.8%，两峰之间的低谷显现出来了。

<details>
<summary>查看 80 帧的亮度剖面和采集记录</summary>

![模拟亮度剖面。原来保留的 64 帧在横坐标 0 和 1 处的平均亮度分别为 777 和 767。错开半个像素的 16 帧在中间测得 612。](examples/figures/microscopy-zh.png)

图中展示剖面中央的原始读数和每半个像素的分组均值。这里只复算了一维模拟数据，没有运行完整的 Drizzle 图像重建。真实样品能否分辨，还取决于光学系统保留了多少细节，以及能否准确估计帧间位移。

[打开模拟项目](examples/microscopy/) · [哈勃观测指南](https://hst-docs.stsci.edu/drizzpac/chapter-2-observational-dithering-options-for-drizzling-data/2-2-selecting-the-right-dither-strategy) · [Drizzle 原论文](https://arxiv.org/abs/astro-ph/9808087)

</details>

### 数据处理 · 西口的借车高峰，藏在东口的库存表里

同一座地铁站，东西两个出口的单车站点相距 350 米。过去四周，早高峰西口平均借出约 39 辆车，东口只有 30 辆。调度组打算下周多给西口配些车。

西口的借车高峰忽早忽晚。Insight 对照[借车记录](examples/bikeshare/departures.csv)和[库存快照](examples/bikeshare/inventory.csv)，发现东口有 10 天被借空，最早在 7:50，最晚在 8:30。于是，它把这 10 天的记录按**东口第一次无车可借的时刻**对齐。

东口借空后第 5 到第 10 分钟，西口平均借出 5.5 辆。相隔一周的同一时段，东口还有车，西口平均只借出 2.5 辆。

**西口多出的订单里，有多少需求其实来自东口？** 如果有人因缺车改去西口，按订单量补车就会反复低估东口的需求。

<details>
<summary>查看 20 个工作日的对照图和原始记录</summary>

![西口每 5 分钟的平均借车量。东口首次无车后第 5 到第 10 分钟，西口平均借出 5.5 辆，对照日为 2.5 辆。](examples/figures/bikeshare-zh.png)

每个缺车日都与相隔 7 天的有车日配对。记录里没有乘客行走路线，也没有地铁出站客流，无法确定有多少人换了站。

[打开模拟项目](examples/bikeshare/) · [单车调度项目 DSSG Bikeshare](https://github.com/dssg/bikeshare) · [GBFS 站点状态规范](https://github.com/MobilityData/gbfs/blob/master/gbfs.md#station_statusjson)

</details>

## 在自己的项目里试试

解压[安装包](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip)，或直接使用仓库里的 [`insight/`](insight/) 文件夹。使用 [Codex](https://developers.openai.com/codex/skills/) 时，把整个文件夹复制到 `~/.agents/skills/`，然后打开自己的项目。

**还没想好具体要问什么？** 一句话就可以开始。

```text
$insight 帮我看看这个项目，你有什么发现？
```

Insight 会顺着一个想法往后看。它后来被采用了吗？当初的权宜之计，有没有渐渐变成大家默认的前提？你已经想明白的部分是起点。如果几条方向都值得深究，Insight 会分别讲清它们的依据和可能性。

**有件事一直想不通？** 像跟同事聊项目一样，说说你遇到了什么，卡在了哪里。

| 你现在的处境 | 可以这样开口 |
| --- | --- |
| 想重新看看方向 | `$insight 我们花了两个月把速度提上来了。现在回头看，项目最大的瓶颈还是速度吗？` |
| 结果和预期对不上 | `$insight 每次改版，测试分数都在涨，怎么用户抱怨的还是那几个问题？` |
| 试了很多次，仍没进展 | `$insight 标定片上明明有两条线。我从叠加 8 帧试到 64 帧，怎么还是只有一个峰？` |
| 想找专业说法 | `$insight 我想知道的是多调一辆车能多满足多少需求。这个问题叫什么？别人是怎么估计的？` |
| 拿不准该怎么选 | `$insight 西口的订单更多。下周能调的车就这么多，我拿不准该不该多给西口一些。` |

拿不准该怎么选时，Insight 会在授权和成本范围内核对最可能改变建议的证据。比如要替换一个旧版本，除了看新版解决了什么，也要查哪些原来能做好的事现在做不到了。

说到「还是只有一个峰」就够了。**你不必先想到哈勃望远镜，才能从天文学里得到启发。** Insight 会主动翻查项目记录，了解别人怎样解决相似的难题，再回到你的材料里核对，看看哪些解释有依据，哪些还只是猜想。

使用 [Claude Code](https://code.claude.com/docs/en/skills) 时，把同一个文件夹放到 `~/.claude/skills/`，将示例中的 `$insight` 换成 `/insight`。

Insight 默认不改项目文件。允许联网时，它只用可公开的通用描述检索。你也可以加一句「只看本地资料」。

<details>
<summary>复算两个案例，运行脚本测试</summary>

在仓库根目录运行以下命令。第一条复算两个案例的数字，第二条运行技能自带的脚本测试。只需 Python 3.9+ 标准库。

```sh
python3 -B examples/verify.py
python3 -B -m unittest discover -s evals -v
```

[技能说明](insight/SKILL.md) · [资料索引](insight/scripts/index_materials.py) · [结果对比](insight/scripts/compare_outcomes.py)

</details>
