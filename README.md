![Insight · 洞见](assets/banner.jpg)

# 洞见 · Insight

简体中文 · [English](README_EN.md) · [快速开始](#在自己的项目里试试) · [安装包 v4.0.1](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) · [MIT](LICENSE)

> 不识庐山真面目，只缘身在此山中。<br>
> —— 苏轼《题西林壁》

Insight 是一个只读的 Agent Skill，设计初衷是帮你发现项目里容易忽略的内在联系，从历史中沉淀新的洞见。它会仔细翻阅已有的设计稿、日志、数据和反馈等等，对照当初的目标，看最近的改动究竟解决了什么，又还有哪些板块值得进一步推进。遇到你反复纠结修改的难题，它还会主动查找那些你可能未曾了解，却又和当前问题息息相关领域的最佳实践，详细说明哪些经验可以借用，哪些成果可以参考。

如果你已经想到了一个办法，却不知道别人怎么称呼它，Insight 也会帮你找到专业术语、相近概念和可以接着读的原始资料。

希望 Insight 能为你提供新的源头活水，助力你才思泉涌。

## 看两个例子

### 1. 构建机越升越快，为什么大家等得反而更久？

> 研发团队给共享的 CI 队列升级了 CPU，八成构建提速了四分之一，监控看板上的平均耗时也明显下降。可群里抱怨没少，团队正准备再花一倍预算换更强的机器。

Insight 翻完构建日志和提交记录，点破了一个容易被看板藏住的错位：**看板按构建次数算平均，开发者在时间轴上随机提交。**

队列里只有两成是全量集成测试，却每次要跑二十多分钟，原本就占掉了七成多的工作时间。给常规构建提速，反而把原本留给小 PR 的短窗口挤得更窄——全量测试在时间轴上占到近八成，随手提一个 PR，十次有八次撞在长等待上。

顺着这个结构，Insight 联结到了排队理论里的[检查悖论](https://ocw.mit.edu/courses/6-262-discrete-stochastic-processes-spring-2011/pages/course-notes/)和工业界的[投机性合并队列](https://docs.gitlab.com/ee/ci/pipelines/merge_trains.html)。思路一下子变了：不必继续给常规机器加钱升配，把预算集中投给那两成重任务做并行分片，或者把快慢任务拆开跑，排队时间就能压到原来的三分之一。

![CI 队列：两成全量测试占掉近八成工作时间，改投重任务分片或拆道隔离后排队大幅下降](examples/figures/ci-queue-zh.png)

<details>
<summary>自己试试这个案例</summary>

```text
$insight 看看 examples/ci-queue 里的资料和记录。我们升配 CPU 后八成构建都提速了，看板均值也在降，为什么真实排队时间几乎没改善？下一步要不要继续换更强的机器？
```

[查看模拟项目](examples/ci-queue/)

</details>

### 2. 刷题正确率涨到九成，为什么两周后新手走了一大半？

> 一款 SQL 练习应用改版后，把同一语法的题打包成专注单元，并加上前置提示卡。当天正确率和好评率大涨，可一周后的综合测验和两周留存却双双下滑，团队打算加推送提醒，顺便把测验改简单一点。

Insight 翻完学习记录和用户回访，注意到一条被顺手沿用的旧规则：只要账户里有到期的复习卡，系统就会把旧章节题目插进当天练习。顺着这条线索把数据拆开，画面立刻变了。

全程顺滑刷完单主题的人，当天正确率高达九成，一周后面对不带标签的综合题却全线失守，原本最想照顾的零基础新手留存腰斩。反倒是少数被旧卡片打断节奏、被迫混着做不同语法的人，当天做得更吃力，一周后依然考得稳、留得住。照着提示一路连对让人以为自己学会了，只是把第一天可控的小卡壳，推迟成了第七天的泄气。

Insight 把这个现象接上了认知心理学的[必要难度](https://doi.org/10.1177/1745691615569000)与[交错练习](https://doi.org/10.1037/edu0000001)，也提醒团队把综合测验改简单等于把唯一说真话的尺子改钝。下一版的方案随之清晰：前两三题保留轻提示帮新手起步，后面主动撤掉提示、穿插易混淆的语法对比，并把衡量标准从当天流畅度换回延迟综合表现。

![刷题应用：纯专注组首日正确率最高，七天后综合测验与新手留存反而跌得最惨；被旧卡混排打断的分组保持了掌握度与留存](examples/figures/study-flow-zh.png)

<details>
<summary>自己试试这个案例</summary>

```text
$insight 看看 examples/study-flow 里的资料和数据。改版后当日正确率、完课率和评分全面大涨，但第 7 天综合测试和第 14 天留存却双双大跌。下一版要不要加推送提醒、把第二周测验改简单一点？
```

[查看模拟项目](examples/study-flow/)

</details>

## 在自己的项目里试试

解压[安装包](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip)，或直接使用仓库里的 [`insight/`](insight/) 文件夹。使用 [Codex](https://developers.openai.com/codex/skills/) 时，把整个文件夹复制到 `~/.agents/skills/`，然后打开自己的项目。

**还没想好具体要问什么？** 一句话就可以开始。

```text
$insight 帮我看看这个项目，你有什么发现？
```

Insight 会顺着一个想法往后看。它后来被采用了吗？当初的权宜之计，有没有渐渐变成大家默认的前提？你已经想明白的部分是起点。如果几条方向都值得深究，Insight 会分别讲清它们的依据和可能性。

有件事一直想不通，也可以像跟同事聊项目一样，说说你试过什么，卡在了哪里。

使用 [Claude Code](https://code.claude.com/docs/en/skills) 时，把同一个文件夹放到 `~/.claude/skills/`，将示例中的 `$insight` 换成 `/insight`。

Insight 默认不改项目文件。允许联网时，它只用可公开的通用描述检索。你也可以加一句「只看本地资料」。

<details>
<summary>复算示例数据，运行脚本测试</summary>

在仓库根目录运行以下命令。第一条复算仓库里的示例数据，第二条运行技能自带的脚本测试。只需 Python 3.9+ 标准库。

```sh
python3 -B examples/verify.py
python3 -B -m unittest discover -s evals -v
```

[技能说明](insight/SKILL.md) · [资料索引](insight/scripts/index_materials.py) · [结果对比](insight/scripts/compare_outcomes.py)

</details>
