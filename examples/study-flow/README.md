# 语法刷题应用 · Study Flow App

**模拟项目。** 一支独立开发团队做了一款面向初学者的 SQL 与编程语法练习应用（每日 15 分钟打卡练习）。

v1 采用随机混编题组（每次练习混合不同语法点），不少新手反馈「刷起来有点卡壳、挫败感强」。团队在 v2 推出了「主题专注模式」：把同一语法点的题目集中编成顺滑的小单元，并在每组前加上一张简短的语法小提示卡。上线后，当日练习正确率、完课率和课后即时评分全线飙升——但两周后复盘发现，v2 用户的第 7 天综合小测成绩和第 14 天留存率反而双双大幅下滑。团队正在考虑 v3 是否要加上第 5 天推送提醒，并把第二周的综合测验改简单一点。

## 目录内容

- [产品迭代与复盘记录](product_notes.md)：v1 到 v2 的改版逻辑、指标变化与 v3 拟议计划。
- [用户访谈与反馈摘录](user_feedback.md)：第一天课后好评与第十天流失回访记录。
- [学习者实验记录](learner_outcomes.csv)：v1（120 人）与 v2（120 人）共 240 名学习者的完整记录。
  - `user_id`：用户编号。
  - `version`：`v1`（旧版混编练习）或 `v2`（新版主题专注模式）。
  - `placement_score`：入营前摸底测验分数（0–100），用于衡量初始基础。
  - `overdue_backlog_cards`：练习当天系统里已到期的历史积压复习卡数量。产品机制规定，无论 v1 还是 v2，若存在到期积压卡，系统会优先将这批来自之前章节的旧卡插入当日练习队列；为 0 时则完全按当前版本默认编排出题。
  - `session_accuracy_pct`：当日练习正确率（%）。
  - `session_completed`：是否完成当日全套练习（1 = 完成，0 = 中途退出）。
  - `post_session_rating`：练习结束时弹窗收集的即时满意度评分（1.0–5.0）。
  - `day7_mixed_quiz_pct`：7 天后不带提示的综合情景测验得分（%，混合多个易混淆语法点）。
  - `day14_retained`：第 14 天是否仍保持活跃（1 = 留存，0 = 流失）。

---

## English

**Simulated project.** An indie product team builds a 15-minute daily SQL and coding syntax practice app.

In `v1`, daily practice sessions shuffled questions across multiple syntax topics, and beginners often said sessions felt bumpy. In `v2`, the team launched “Topic Focus” mode: grouping same-topic questions into smooth blocks preceded by a brief tip card. Immediate metrics soared—in-session accuracy, completion rate, and instant post-session ratings all jumped. Yet two weeks later, `v2` learners scored much lower on the Day-7 mixed quiz and retained far worse on Day 14. The team is now considering adding Day-5 push reminders and easing the Week-2 quiz in `v3`.

- [product_notes.md](product_notes.md): `v1` → `v2` redesign rationale, dashboard metrics, and proposed `v3` ideas.
- [user_feedback.md](user_feedback.md): Day-1 thumbs-up comments vs. Day-10 churn exit interviews.
- [learner_outcomes.csv](learner_outcomes.csv): 240 learners (120 `v1`, 120 `v2`), including `placement_score`, `overdue_backlog_cards` (overdue cards from prior chapters automatically injected into the day's queue in both versions when non-zero), `session_accuracy_pct`, `session_completed`, `post_session_rating`, `day7_mixed_quiz_pct`, and `day14_retained`.
