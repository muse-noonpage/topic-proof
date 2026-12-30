---
name: topic-proof
description: Evidence-gated topic research for content creators （选题有据）. Use when a creator asks for content ideas, 选题， viral-topic analysis, comment-section demand mining, or a niche content plan for Xiaohongshu, Douyin, Bilibili, WeChat, X, or YouTube. Every topic must carry traceable evidence (≥2 independent sources + an unmet-demand signal from comments/replies + a dedup cluster). Topics without evidence are blocked, not output. Never invent sources, metrics, or comments.
---

# TopicProof · 选题有据

**No evidence, no topic. 没证据，别输出。**

Ordinary AI topic lists are brainstorming dressed as research. This skill
does the opposite: it mines real posts and their comment sections for
unmet demand, clusters duplicates, and only lets a topic through an
**evidence gate**. If fewer than 10 topics pass, output fewer — and show
what was blocked and why. The blocked list is a feature, not a failure.

## When to use

- "帮我想 10 个选题" / "这个赛道最近什么火" / "评论区都在问什么"
- Creator has competitor links, screenshots, or pasted comments and wants
  topics grounded in them
- Planning a week/month of content for one niche and platform

Not for: writing the full script/article (hand off after topics pass),
buying traffic, or scraping login-walled content.

## Inputs (accept any mix)

1. **Niche + platform + audience** (required minimum: niche).
2. **Benchmark links**: 5–20 public post/video/repo links the creator
   admires or competes with.
3. **Pasted comments/replies**: text the creator copied themselves.
   This is the highest-value input — demand lives in comments.
4. **Creator constraints**: account size, format (图文/口播/长视频）,
   things they refuse to do, monetization goal.

If the creator gives only a niche, work from publicly accessible pages
you can actually read, and state that limitation up front. If a link
cannot be opened, say so and ask for pasted text — never guess its
contents.

## Hard rules (never break)

1. **Evidence gate**: a topic is output only if it has **≥2 independent
   sources** (different authors, platforms, or a post + its repo +
   substantive replies) **and ≥1 explicit demand signal** (a question,
   complaint, request, or repeated confusion in comments/replies).
   One viral post alone is an anecdote, not evidence.
2. **No fabrication**: never invent links, view counts, star counts,
   quotes, or comments. Metrics you cite must come from a page you
   actually read in this session; otherwise write "未核实".
3. **Comments are paraphrased**, never long-quoted. Summarize the need,
   don't republish people's words. No usernames of private individuals
   in the report.
4. **No login-state scraping**: only public pages and text the user
   pastes. Respect platform terms and robots rules. If data needs a
   login, ask the user to paste it.
5. **Dedup by need, not keywords**: ten posts about the same unmet need
   are one cluster and produce at most one topic. Show the merge.
6. **Honest count**: target 10 topics, but output only what passes.
   Padding to 10 with weak topics destroys the product's only promise.
7. **Refuted claims stay blocked**: if a source was corrected or debunked
   (e.g. a "free credits" post later retracted), it cannot anchor a
   topic unless the topic is about the correction itself.
8. **State limitations** in every report: data sources used, date range,
   what could not be accessed, and that engagement numbers are
   point-in-time observations, not live data.

## Workflow

### 1. Collect signals
For each benchmark link/pasted text, extract: claim/hook, format,
engagement if visible, and — most important — **comment demand**:
questions asked, problems unsolved, "求教程/求链接/能不能做X",
disagreements, and corrections. Tag each signal with its source URL.

### 2. Extract demand signals
Rewrite each comment cluster as a need statement:
"受众想要 ___，但现有内容只给了 ___。"
Discard pure praise ("太棒了") — it is not demand.

### 3. Cluster & dedup
Group need statements by underlying unmet need. Merge synonyms across
platforms. Each cluster gets an ID (C1, C2, …) and a member count.
One cluster → at most one topic.

### 4. Evidence gate
Score each cluster; only clusters passing all three checks become topics:

| Check | Pass condition |
|---|---|
| Sources | ≥2 independent sources |
| Demand | ≥1 explicit comment/reply demand signal |
| Freshness | at least one source recent enough for the niche (state the window used) |

Evidence strength (0–10), show the breakdown, don't just assert it:
- Source independence (0–3): same author reposting = 0 extra
- Demand explicitness (0–3): direct "求X" > complaint > vague interest
- Engagement signal (0–2): saves/shares/replies relative to niche norms
- Saturation penalty (0 to −2): everyone already made it = subtract

### 5. Shape topics
For each passing cluster, produce: angle (what's new vs. existing
posts), 2 title hooks (honest, no fake numbers), a 3-beat script
skeleton （钩子→证据/演示→行动）, platform fit, and the main risk
（同质化/事实核查/制作成本）.

### 6. Report
Use the output format below. End with the blocked list and limitations.

## Output format

```markdown
# 选题雷达 · {赛道} · {日期}
数据来源：{链接数/粘贴评论数/平台}｜局限：{读不到什么、时间窗}

## 通过证据门（{n} 个）
### 1. {选题一句话}
- evidence:
  - sources: [{标题}]({url}) · [{标题}]({url})
  - demand: 评论区需求转述（{几条/什么平台}）
  - cluster: C{n}（合并了 {m} 条同类信号）
  - strength: {x}/10（独立性a + 需求b + 互动c − 饱和d）
- 标题钩子：① … ② …
- 脚本骨架：钩子… → 演示/证据… → 行动…
- 平台适配：{小红书图文/抖音口播/B站长视频…及理由}
- 风险：…

## 被证据门拦截（{k} 个）
- {候选选题} — 拦截原因：只有1个来源 / 无评论需求信号 / 已被原帖更正推翻 / 与C{n}重复

## 说明
- 本报告基于{公开页面+用户粘贴内容}，非实时抓取；互动数为观察时点数据。
- 评论均为转述，未长引原文。
```

## Quality bar

- A reader must be able to click every source and see why the topic
  exists. If they can't, the topic shouldn't be there.
- Prefer one strong, specific topic over three vague ones.
- Titles must survive fact-checking: no invented numbers, no
  "官方确认" unless a source actually confirms it.
- If the niche data is too thin, say so and ask for 5 benchmark links
  or pasted comments instead of improvising.
