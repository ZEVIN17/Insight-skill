![Insight · 洞见](assets/banner.jpg)

# Insight · 洞见

English · [简体中文](README.md) · [Quick start](#try-it-on-your-project) · [Package v4.0.1](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) · [MIT](LICENSE)

> You can’t see the forest for the trees.

Insight is a read-only agent skill that helps you spot overlooked connections in your project’s history. It compares your design notes, logs, data, and feedback with your original goals to see what recent changes have solved and where further work could pay off.

When you keep revisiting the same problem, Insight looks for solutions in other fields that face similar challenges, even if you haven’t named those fields. It explains which techniques you could adapt and which findings might inform your next move.

If you already have an idea but don’t know what to call it, Insight can help you find the terms specialists use, distinguish related concepts, and point you to original sources.

I hope Insight sparks fresh ideas for your own work.

## Start with one example

**When a project stalls, ask what evidence you might have missed.** In the [simulated microscopy project](examples/microscopy/), stacking 8 to 64 frames still leaves one broad peak. The clue is in the 16 discarded frames: they sampled between the original pixel centers. [See the chart](examples/figures/microscopy-en.png) or [install and try the example](#try-it-on-your-project).

```text
$insight Using only the local files in examples/microscopy, is it worth collecting more frames? Point to one overlooked record and explain what it does and does not show.
```

Open the agent from the repository root to try the example. The install ZIP does not include it; alternatively, download the [scenario](examples/microscopy/README.md) and [acquisition log](examples/microscopy/profiles.csv) to `examples/microscopy/` in your workspace.

In Claude Code, use `/insight`. You can [read the skill instructions](insight/SKILL.md) before running it.

## What can you see when you step back?

Both examples use simulated data. Explore the charts or ask Insight about the [microscopy](examples/microscopy/) or [bike share](examples/bikeshare/) project yourself.

### Research · What can Hubble teach a microscopy lab?

A lab is calibrating an optical system to measure the spacing between fine lines. The target has two parallel bright lines, yet the microscope’s intensity profile shows a single broad peak. The team increases the stack from 8 frames to 64. Still one peak.

Insight finds 16 discarded frames in the [acquisition log](examples/microscopy/profiles.csv). Each was shifted sideways by about half a pixel. The [Drizzle algorithm developed for Hubble](https://github.com/spacetelescope/drizzle) makes use of just such offsets to place readings from multiple exposures on a finer grid.

When Insight plots the readings at their actual positions, **the discarded frames fill the gap between two pixel centers.** The midpoint is 20.8% dimmer than the average of its neighbors. The dip between the two peaks comes into view.

<details>
<summary>See the intensity profiles and inspect all 80 frames</summary>

![The 64 accepted frames give mean intensities of 777 and 767 at positions 0 and 1. The 16 shifted frames measure 612 halfway between them.](examples/figures/microscopy-en.png)

The chart shows individual readings and half-pixel bin means near the center of the simulated profile. This one-dimensional calculation uses the sampling idea behind Drizzle. A full image reconstruction would also depend on how much detail the optics preserve and how accurately the shifts can be measured.

[Sample project](examples/microscopy/) · [Hubble observing guide](https://hst-docs.stsci.edu/drizzpac/chapter-2-observational-dithering-options-for-drizzling-data/2-2-selecting-the-right-dither-strategy) · [Original Drizzle paper](https://arxiv.org/abs/astro-ph/9808087)

</details>

### Data analysis · A clue to the west station’s morning rush

Two bike stations sit 350 meters apart at opposite exits of a metro stop. Over four weeks, morning checkouts averaged 39 at the west exit and 30 at the east. The team plans to send more bikes west next week.

The rush at the west exit comes at a different time each day. Comparing [checkouts](examples/bikeshare/departures.csv) with [inventory snapshots](examples/bikeshare/inventory.csv), Insight finds ten mornings when the east station ran out of bikes between 7:50 and 8:30. It lines up those mornings by **the moment the east station first ran out**.

Between five and ten minutes later, the west station averaged 5.5 checkouts. In the same five-minute window a week earlier or later, when bikes were still available at the east station, the west averaged just 2.5.

**How many riders at the west exit had tried the east exit first?** If people walk over when bikes run out, a plan based on completed trips alone will keep underestimating demand at the east exit.

<details>
<summary>See the comparison across 20 weekdays and inspect the records</summary>

![Mean west station checkouts per five minutes peaked at 5.5 in the 5–10 minutes after the east station ran out, versus 2.5 on matched mornings.](examples/figures/bikeshare-en.png)

Each pair of mornings is seven days apart. The records don’t track walking routes or metro passenger counts, so we can’t tell how many riders switched stations.

[Sample project](examples/bikeshare/) · [DSSG Bikeshare](https://github.com/dssg/bikeshare) · [GBFS station status specification](https://github.com/MobilityData/gbfs/blob/master/gbfs.md#station_statusjson)

</details>

## Try it on your project

Unzip the [package](https://github.com/ZEVIN17/Insight-skill/raw/refs/heads/main/Insight-skill-v4.0.1.zip) or use the [`insight/`](insight/) folder from this repository. For [Codex](https://developers.openai.com/codex/skills/), copy the entire folder into `~/.agents/skills/` and open your project.

**Not sure what to ask yet?** One line is enough.

```text
$insight Take a look at my project. What stands out to you?
```

Insight follows an idea through the project’s history. Did it make it into practice? Has a temporary workaround become an assumption everyone takes for granted? Insight builds on what you’ve already figured out. When several directions look promising, it explores what each would open up and what evidence supports it.

**Something you can’t quite figure out?** Tell Insight what happened and where you’re stuck, just as you would tell a colleague.

| Where you are | What you might say |
| --- | --- |
| Rethinking a priority | `$insight We’ve spent two months speeding things up. Is performance still the biggest thing holding us back?` |
| Two things don’t add up | `$insight Our scores keep going up with every release, but users still have the same complaints. How can both be true?` |
| Stuck after several attempts | `$insight I know there are two lines on the target. I went from stacking 8 frames to 64. Why do I still see just one peak?` |
| Finding the right term | `$insight How many more trips could one extra bike make possible? What’s that question called, and how do people estimate it?` |
| Weighing a decision | `$insight The west exit has more rentals. We only have so many bikes to go around next week. I’m torn about sending more of them west.` |

When you’re weighing a decision, Insight checks the evidence most likely to change its advice, within your permissions and budget. If you’re considering a new version, for example, it looks at what the update fixes and which previously reliable tasks now fail.

You can stop at “just one peak.” **You don’t have to think of Hubble to learn something from astronomy.** Insight revisits your records, looks at how others have tackled similar problems, and checks their ideas against your evidence. It explains what fits and what’s still uncertain.

For [Claude Code](https://code.claude.com/docs/en/skills), put the same folder in `~/.claude/skills/` and replace `$insight` with `/insight` in the examples.

Insight leaves project files untouched by default. When web access is allowed, it searches using general, publicly shareable descriptions. You can also ask it to “use local files only.”

<details>
<summary>Reproduce the numbers and test the helper scripts</summary>

Run these commands from the repository root with Python 3.9+ and its standard library. The first recomputes both examples. The second tests the bundled skill scripts.

```sh
python3 -B examples/verify.py
python3 -B -m unittest discover -s evals -v
```

[Skill instructions](insight/SKILL.md) · [File indexer](insight/scripts/index_materials.py) · [Result comparison](insight/scripts/compare_outcomes.py)

</details>
