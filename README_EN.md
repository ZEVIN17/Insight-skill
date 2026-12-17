![Insight · 洞见](assets/banner.jpg)

# Insight · 洞见

English · [简体中文](README.md) · [Quick start](#try-it-on-your-project) · [Package v4.0.1](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) · [MIT](LICENSE)

> You can’t see the forest for the trees.

Insight is a read-only agent skill that helps you spot overlooked connections in your project’s history. It compares your design notes, logs, data, and feedback with your original goals to see what recent changes have solved and where further work could pay off.

When you keep revisiting the same problem, Insight looks for solutions in other fields that face similar challenges, even if you haven’t named those fields. It explains which techniques you could adapt and which findings might inform your next move.

If you already have an idea but don’t know what to call it, Insight can help you find the terms specialists use, distinguish related concepts, and point you to original sources.

I hope Insight sparks fresh ideas for your own work.

## Two examples

### 1. Builds got faster after a CPU upgrade—why did developers wait longer?

> An engineering team upgraded the runners on their shared CI queue. Eighty percent of builds got a quarter faster and dashboard averages dropped, yet engineers kept waiting ten minutes or more. The team was about to double its budget on even bigger machines.

Reading through the build logs and PR timestamps, Insight caught a quiet mismatch hiding behind the dashboard: **dashboards average by run count, while engineers submit along the wall clock.**

Only one in five runs was a full integration test, yet each took over twenty minutes and already ate more than seventy percent of the workday. Speeding up regular builds squeezed the short green-light windows even tighter—leaving full integration tests occupying nearly eighty percent of the clock, so four out of five random PRs landed straight in a long stall.

Following that pattern led Insight to the [Inspection Paradox](https://ocw.mit.edu/courses/6-262-discrete-stochastic-processes-spring-2011/pages/course-notes/) in queueing theory and [speculative merge trains](https://docs.gitlab.com/ee/ci/pipelines/merge_trains.html). The next step flipped: stop paying to speed up fast runners, redirect that budget into parallelizing the heavy integration runs, or split fast and slow lanes to cut waiting time by two thirds.

![CI queue: 20% heavy runs occupy nearly 80% of the clock; sharding heavy runs or splitting lanes cuts wait dramatically](examples/figures/ci-queue-en.png)

<details>
<summary>Try this example yourself</summary>

```text
$insight Look at the files and logs in examples/ci-queue. After upgrading CPUs, 80% of builds got faster and our dashboard average dropped, yet real PR queue wait barely moved. Should we upgrade to bigger machines next?
```

[Open the simulated project](examples/ci-queue/)

</details>

### 2. Practice accuracy hit 90%—why did beginners leave two weeks later?

> After redesigning an SQL practice app into smooth single-topic blocks with brief upfront tips, Day-1 accuracy and ratings jumped. Yet a week later, mixed-quiz scores and two-week retention both dropped sharply. The team planned to add push reminders and make the Week-2 quiz easier.

Looking through the learner records and exit interviews, Insight noticed a legacy rule no one had thought twice about: whenever a learner had overdue review cards, the app mixed older chapters into the day’s session. Splitting the cohort along that line changed the entire story.

Learners who sailed through pure single-topic sessions scored ninety percent on Day 1, then fell apart on unprompted mixed questions a week later—with beginners losing more than half their retention. Meanwhile, the small group whose flow was interrupted by old cards struggled more on Day 1, yet held steady a week later and stuck around. Following upfront tips made progress feel effortless, only deferring manageable Day-1 friction into Day-7 discouragement.

Insight connected this to [desirable difficulties](https://doi.org/10.1177/1745691615569000) and [interleaved practice](https://doi.org/10.1037/edu0000001) in cognitive psychology—and warned that simplifying the mixed quiz would only dull the one honest measure left. The next iteration became clear: keep two or three guided warm-up items, fade the tip card, mix confusable syntax pairs intentionally, and judge releases by delayed mixed recall rather than Day-1 smoothness.

![Study app: pure focus mode peaked on Day 1 then collapsed on Day-7 mixed quizzes and beginner retention, while learners interrupted by old cards held steady](examples/figures/study-flow-en.png)

<details>
<summary>Try this example yourself</summary>

```text
$insight Look at the notes and data in examples/study-flow. After our redesign, Day-1 accuracy, completion, and ratings all surged, yet Day-7 mixed quiz scores and Day-14 retention fell sharply. Should we add push reminders and make the Week-2 quiz easier?
```

[Open the simulated project](examples/study-flow/)

</details>

## Try it on your project

Unzip the [package](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) or use the [`insight/`](insight/) folder from this repository. For [Codex](https://developers.openai.com/codex/skills/), copy the entire folder into `~/.agents/skills/` and open your project.

**Not sure what to ask yet?** One line is enough.

```text
$insight Take a look at my project. What stands out to you?
```

Insight follows an idea through the project’s history. Did it make it into practice? Has a temporary workaround become an assumption everyone takes for granted? Insight builds on what you’ve already figured out. When several directions look promising, it explores what each would open up and what evidence supports it.

If something has been puzzling you, tell Insight what you’ve tried and where you got stuck, just as you would tell a colleague.

For [Claude Code](https://code.claude.com/docs/en/skills), put the same folder in `~/.claude/skills/` and replace `$insight` with `/insight` in the examples.

Insight leaves project files untouched by default. When web access is allowed, it searches using general, publicly shareable descriptions. You can also ask it to “use local files only.”

<details>
<summary>Reproduce the numbers and test the helper scripts</summary>

Run these commands from the repository root with Python 3.9+ and its standard library. The first recomputes the figures from the sample data. The second tests the bundled skill scripts.

```sh
python3 -B examples/verify.py
python3 -B -m unittest discover -s evals -v
```

[Skill instructions](insight/SKILL.md) · [File indexer](insight/scripts/index_materials.py) · [Result comparison](insight/scripts/compare_outcomes.py)

</details>
