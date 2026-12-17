# CI 构建队列 · CI Build Queue

**模拟项目。** 研发团队使用一条共享的单泳道持续集成（CI）合并队列：每次只执行一个构建批次，当前批次结束后立即拉取排队中的新 PR 进入下一轮。

v1 阶段，开发者经常在群里吐槽「提个小 PR 也要干等十几分钟」，但监控看板显示平均每轮构建只有 6 分钟左右，中位数更是只有 2 分钟。v2 阶段，基础设施团队把构建机 CPU 升配了 25%（月成本增加约 40%），看板上的中位批次耗时立刻降到了 1.6 分钟、均值降到 5.4 分钟——可开发者反馈等待体感几乎没变，甚至更常撞上长等待。团队正在评估 v3 要不要继续升配到更高主频的 16 核机器。

## 目录内容

- [运维与迭代记录](ops_notes.md)：v1 现象、v2 升配方案与成本，以及 v3 拟议计划。
- [开发者反馈摘录](dev_feedback.md)：v1 与 v2 上线后工程群里的真实吐槽。
- [构建批次记录](cycles.csv)：v1（200 个连续批次）与 v2（225 个连续批次）的完整时间线。
  - `version`：`v1`（原配置）或 `v2`（CPU 升配后）。
  - `cycle_id`：批次编号。
  - `batch_type`：`standard`（常规增量构建）或 `full_suite`（涉及公共依赖或数据库结构变更时触发的全量集成测试）。
  - `start_min` / `duration_min` / `end_min`：该批次在连续工作时钟上的起止时间与耗时（分钟）。
- [PR 排队等待记录](pr_events.csv)：同一时间轴上各随机提交的 500 个 PR（v1、v2 各 500 条）。
  - `submit_min`：PR 提交时刻（分钟）。
  - `active_cycle_id` / `active_batch_type`：提交瞬间队列正在执行的批次及类型。
  - `queue_wait_min`：PR 提交后等待当前批次结束、轮到自己开始构建的排队时间（分钟），等于 `active_cycle.end_min - submit_min`。

---

## English

**Simulated project.** An engineering team runs a shared single-lane CI merge queue: one build batch executes at a time, and newly submitted PRs wait until the active batch finishes before entering the next run.

In `v1`, developers frequently complained about 10–15 minute waits even for tiny PRs, even though the infra dashboard showed a mean batch duration of ~6 minutes and a median of ~2 minutes. In `v2`, the team upgraded runner CPUs by 25% (+40% monthly cloud spend), cutting the dashboard median batch duration to 1.6 minutes and mean duration to 5.4 minutes—yet developers reported that real wait times barely improved and even felt worse. The team is now debating whether `v3` should upgrade to 16-core high-clock runners.

- [ops_notes.md](ops_notes.md): `v1` baseline, `v2` hardware upgrade details, and proposed `v3` plan.
- [dev_feedback.md](dev_feedback.md): developer Slack comments from `v1` and `v2`.
- [cycles.csv](cycles.csv): continuous timeline of 200 `v1` cycles and 225 `v2` cycles (`standard` vs. `full_suite`).
- [pr_events.csv](pr_events.csv): 500 PR submissions per version on the same timeline, with `queue_wait_min` (`active_cycle.end_min - submit_min`).
