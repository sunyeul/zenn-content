---
name: zenn-blog-writing
description: Use when drafting, revising, structuring, polishing, or preparing a Japanese Zenn technical article, including title/table-of-contents ideation, story framing from a project or paper, figure placement, references, front matter, and casual sharing copy for Slack or social posts.
---

# Zenn Blog Writing

## Overview

Use this skill to turn technical work into a Zenn-ready Japanese article. Choose the structure for the article’s role, and make the reader’s reason to care clear before implementation details. For build and adoption stories, start from the problem and what changed; for tutorials, establish what the reader can try and learn. Keep claims restrained and evidence concrete.

## Core Principle

Center the reader’s task: what they want to do, what the technology now makes possible or easier, and what this article helps them verify. Match that promise to the article’s role. A hands-on introduction earns its value through an accessible starting point and useful comparisons; an experiment post earns it through a question, evidence, and interpretation. Do not require an original finding from a tutorial or pull a planned follow-up experiment into its scope.

## Workflow

1. Identify the article role, reader, and promise.
   - Infer these from the request and current artifacts; ask only when ambiguity materially changes the work.
   - Formulate the reader’s situation, newly possible action, and intended takeaway before choosing sections. Keep this planning concise rather than adding a separate audience section by default.
   - For revisions, establish what must stay unchanged and whether the user wants shorter prose. Preserve boundaries between this article and any planned follow-up.
   - Distinguish an experiment report from a guide meant to be rerun. For the latter, explain result patterns and decision criteria without rewriting the narrative around one saved run; concrete outputs may illustrate the guide without becoming universal conclusions.
2. Gather source material.
   - Read current local artifacts before revising claims: notebooks, stored outputs, figures, reports, code, and environment details. Prefer them over older notes; distinguish stored execution evidence from a fresh run and reconcile version differences where supported.
   - Find evidence of the promised change: a working example, before/after comparison, or observed result. Do not infer execution from code or use output placeholders as findings.
   - When code must remain untouched, preserve fenced code and output blocks exactly and compare them before and after editing. Verify existing result numbers and image/link targets separately; change them only within the authorized scope.
   - Browse only when the article relies on current platform rules, external papers, product docs, or public references.
   - For papers or external docs, cite the primary source.
   - When adapting a notebook, reconcile its figures, tables, and bibliography with the article. Select supporting material deliberately, include requested outputs, and verify missing reference links rather than silently dropping entries.
3. Choose the story shape.
   - Default to issue-driven storytelling for tooling, implementation, adoption, and AI-agent experiment posts.
   - Show a concrete before/after early when the value is not obvious: what was hard to inspect, operate, explain, or trust before, and what became easier after.
   - Keep implementation/design lightweight until the reader understands why the change matters.
   - For tutorials and API walkthroughs, give the reader a brief reason to try the example, then move into the runnable sequence. Avoid forcing an invented pain story or an original-research structure onto usage guidance.
   - For concept explainers, carry one concrete example through the mechanism, its limits, and its uses; neither a pain story nor an original result is needed.
4. Draft in Japanese for Zenn.
   - Use `##` as the first visible heading level after front matter.
   - Avoid overly flat outlines. Use `##` for major story beats, `###` for sub-questions or phases inside that beat, and `####` for compact examples, caveats, or before/after details.
   - Put concrete inputs and the purpose of the comparison before array shapes or API details, unless the reader needs a lookup reference.
   - Keep explanations economical: replace jargon with a useful explanation while removing nearby repetition. When readability or brevity is requested, compare prose length excluding code/output blocks; use growth as a review signal, not a fixed reduction target.
   - Give each experiment a readable result and its meaning, followed by the relevant limit. For rerunnable guides, explain what different outcomes would mean. “Look at the graph” and caveats alone do not answer the question. Separate observed result, interpretation, and speculation.
   - Keep translation history, local paths, and saved-output provenance out of reader-facing prose unless needed for understanding or reproduction. Report execution status accurately to the user without turning that work report into article boilerplate.
   - For this project, default editable table displays to two decimal places and counts to integers. Retain more precision where rounding hides a small value, changes a decision, or obscures a meaningful difference; preserve source calculations and protected outputs.
5. Add Zenn front matter when creating an article file.
   - In this project, read [docs/zenn-operations.md](../../../docs/zenn-operations.md) before creating, publishing, renaming, or deleting an article or its images. It defines slug, title, topic, and image rules and the PR workflow, and takes precedence over this skill.
   - Include `title`, `emoji`, `type: "tech"` or `"idea"`, `topics`, and `published: false` for new drafts; preserve existing publication settings unless asked to change them.
   - Match the title and topics to the final reader promise and actual scope. For hands-on and experiment posts, prefer the technology plus a concrete question or action over a generic topic label. When consulting trending articles, borrow structural ideas rather than unsupported surprises or claims. Keep topics short and lowercase where natural.
6. Add links and references.
   - Use GitHub file links for repo artifacts when the article targets public readers.
   - Prefer commit-pinned links for reproducibility; honor explicit requests for `main` links, including pre-merge drafts, without claiming that the destination is already available.
   - For runnable tutorials, put a notebook or equivalent execution link near the first useful entry point. For this project, prefer a direct Colab link or badge over notebook paths and upload instructions; present a featured previous Zenn article as a standalone URL for a link card. Keep inline citations for supporting references. Derive repository paths from the actual project and verify them.
   - Include primary paper/source links in `参考`.
7. Choose figures by the job they do.
   - Give every figure a distinct job, such as showing a mechanism, a comparison, or a result the prose cannot convey as quickly. Let the article’s role set the number.
   - Avoid adding every report chart if a table and one summary figure already communicate the message.
8. Polish for publication and sharing.
   - Revisit title, introduction, and conclusion together: they should promise and answer the same question. Remove duplicated agendas and benefit summaries; keep final results within the comparisons actually performed.
   - Before delivery or publication, use [references/zenn-publication-checklist.md](references/zenn-publication-checklist.md) for the final artifact checks. Report static checks, saved outputs, fresh execution, and rendered inspection according to what was actually verified.
   - **REQUIRED SUB-SKILL:** Use cognitive-rhythm-writing when drafting or revising body prose. Apply it after the article's structure, evidence, and claims are stable; preserve this skill's Zenn, terminology, link, and claim-discipline requirements.
   - Skip the sub-skill when the task covers only an outline, title options, front matter, references, or sharing copy and no article body prose is being drafted or revised.
   - When asked, draft casual Slack/social copy separately from the article.

## Zenn Markdown Notes

Use official Zenn docs for details when needed:

- Markdown guide: https://zenn.dev/zenn/articles/markdown-guide
- Zenn CLI guide: https://zenn.dev/zenn/articles/zenn-cli-guide

Useful reminders:

- Image syntax supports alt text, width hints, and captions on the following line.
- A GitHub file URL on its own line can render as an embed; inline links are better for light references.
- Mermaid is supported, but keep diagrams short and simple.
- Skip `html-embed` when the surrounding explanation or a Markdown table already answers the reader’s question. Use it when the layout makes a relationship, boundary, or flow easier to follow. Prefer a table or Mermaid when readers need to compare values or see all branches at once. Use images for screenshots and experiment plots. Check the [official beta guidance](https://info.zenn.dev/2026-11-11-html-embed) for supported markup and limits.
- Use short bullets for parallel conditions or findings, numbered lists for steps, and tables for real comparisons. Keep causal reasoning and interpretation in connected prose where a list would fragment them.
- Use `:::details` for optional background and `:::message` sparingly for essential caveats. Do not hide prerequisites in collapsed sections.
- If code dominates length, propose collapsing ancillary code or moving it to the notebook rather than compressing necessary explanations. Respect code-preservation and visibility requirements, and keep the runnable order intact.

## Article Design Patterns

Before outlining a new article or restructuring a draft, read the matching pattern in [references/article-patterns.md](references/article-patterns.md). Treat its headings as starting points, not required titles.

| Article role | Pattern |
|---|---|
| Build, tooling, or adoption story | Default: Issue-Driven Technical Post |
| AI-agent workflow, evaluation, or trace | Issue-Driven AI Agent / Experiment Post |
| Own experiment that starts from a paper | Paper-Inspired Project |
| Tutorial, usage, or operations guide | Usage-Oriented Tooling Post |
| Question, comparison, and result | Experiment Post |
| How a method works and where it is used | Concept Explainer |

## Experiment Article Checklist

For experiment, paper-implementation, or tool-validation posts, make the body understandable without opening artifact links. Check the question, setup, comparison, observed result, interpretation, and limit at the level the claim requires. For original experiments, include the hypothesis and representative cases when relevant; a hands-on demonstration need not establish novelty or general superiority.

Keep infrastructure, experiment discipline, and individual experiment results in separate sections. When improvement is the point, show what changed in prose, a small table, or a short before/after excerpt before linking to the full artifact.

When an article already has several tables, prefer bullets for light appendix-like notes unless a table adds real comparison value.

## Terminology and Link Discipline

Preserve essential technical terms and exact API identifiers. Lead with a natural Japanese label, introduce the English term once when useful, and reuse the label consistently. Explain unfamiliar terms where the reader needs them; avoid duplicating the same definition in headings, prose, lists, and captions. An analogy may introduce a concept but does not replace its meaning.

For figure text, use the article's body language and reuse the exact terms already chosen in the prose.

Links support explanation; they do not replace it. Summarize the relevant file, commit, paper, or result in the article first. Keep mid-body GitHub file links sparse, and move verification or extra exploration links to `参考` when they would interrupt the reading flow.

## Figure Guidance

Before adding figures, state what each figure should save the reader from mentally reconstructing.

Good figure candidates:

- One concept diagram for the central mechanism.
- One architecture/workflow diagram for role or data boundaries.
- One summary result figure when results are central.

For result figures, summarize the key signal instead of repeating the full result table.

Avoid:

- Figures that could be removed without the reader losing a step, comparison, or result.
- Duplicating a table with several near-identical charts.
- Dense labels that will be unreadable on mobile.

When editing generated figures, prefer adding final labels deterministically with a local image tool or design app rather than relying on generated text.

## Claim Discipline

Use precise language:

- `今回の実験では...` for observed results.
- `示唆しています` for plausible interpretation.
- `まだ言えません` for unsupported causal/general claims.
- Separate predictive result from causal-process evidence.

For experiments with AI agents, explicitly describe context boundaries, allowed artifacts, and role separation if those affect validity.

## Sharing Copy

For Slack or casual internal sharing, avoid a hard-sell tone. Adapt this shape to the article and occasion instead of reusing its wording:

```markdown
[書いたこと、またはきっかけを1文で]

[paper/tool/project] を[読んで/使って]気になった、
「[small question]」
という問いを、[small experiment/tool] で試してみました。

[practical points] みたいな話も書いています。

▼記事はこちら
[URL]
```

Open with something true of this post. Do not claim a long gap since the last article, or a motive or reaction, unless the user said so or the record supports it.

Keep sharing copy shorter than the article intro and more casual than the article body.
