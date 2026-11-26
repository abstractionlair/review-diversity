# Review Diversity

## Background and Motivation

For a good amount of time I've sensed that I _should_ be able to delegate more to AI models for software development than people were doing. All aspects of it. But I knew this required a good process and scaffolding and I worried about getting burned if I didn't spend a lot of time reviewing everything. And I did find out through some experiments that I couldn't trust full-on vibe coding. Models were fast enough and good enough that I'd become the bottleneck. So more delegating would mean more productivity _if_ I could ensure quality. At least to the same amount I can when I write and review code or, in a work setting, when one colleague writes and another reviews. And the work setting was a good example. There's a very good reason we have different people review code than the people who wrote it. There's also a reason it helps to have other people review natural language writing. So I looked for ways to add independence to model reviews of model written code, and other artifacts. A few ways, which add varying levels of independence, are:
  * Using the same model but with a different, review-focused prompt and/or skills
  * Using the same model but with a different, review-focused prompt and/or skills, _and_ a different harness with different tools
  * Using a different model from the same family of models
  * Using a different model from different families
  * Using a combination of the different choices above

The pattern I settled on for personal projects, in a casual, ad-hoc manner was me, manually launching different harnesses with different models and asking one to write something and another to review it. Not in scope for the project described below, I also considered writing tests as a review-like function and often had yet another model write those or all the models I had available write some and merge them into one suite. From my informal observations this worked very well. Especially having Claude write and a GPT review. Though the optimum kept moving as models and harnesses were upgraded. You could fairly say that the improvement from having multiple models write multiple test suites isn't much of a discovery. That's "just" spending more tokens. But the writing and reviewing steps were going to happen anyway and so don't change costs dramatically and, in that case, any improvement is a quality-code-per-dollar win.

At work I only had access to a single frontier model but 1) we have our own internally developed harness with different system prompts, tools, and maybe other differences, and 2) access to less capable open models. This was the environment in which I found _some_ benefit from switching harnesses and prompts/skills. Improvement over using the same model and harness combination just changing the prompt. I also found the less-capable open models still added value, but they did better with more targeted reviews. Both less code/text to review and limiting them to specific kinds of errors, etc. For cost reasons the project below most resembles my use of the open models at work.

## Begin Semi-Formal Mode

(Also, from here down the text is largely written by Claude. I have hesitation having models write text that's about what I think, what my preferences or motivations are, or advocating for things in my name. But for objective things, "just the facts", I think it's helpful. But I don't want to obfuscate it.)

## What this is

An experiment designed to gather publishable evidence for three observations
from months of multi-model code-review practice, backed by this repository so
that the results are reproducible. Each hypothesis is a version of the
intuition in the section above — that independence between writer and
reviewer is worth something — made precise enough to test:

- **H1 — author-reviewer independence.** A reviewer from a different model
  lineage than the code's author finds more real bugs than a reviewer from
  the same lineage; that is, models are worse at reviewing their own
  family's output.
- **H2 — diversity bonus.** A panel of k models from different families
  finds more real bugs than k independent samples of the single best model
  at the same call count. The compute-matched control is load-bearing: more
  samples of anything find more bugs; the claim worth testing is that
  heterogeneity itself contributes beyond sample count.
- **H3 — point, don't explain.** Less-capable models find more real bugs
  when asked only to point at suspicious locations (file:line, no
  justification) than when asked to write full explanatory reviews. The
  companion false-discovery rate is reported alongside recall so the effect
  cannot be manufactured by simply flagging more.

## Design commitments

The experiment's credibility rests on a few disciplines, to be locked by
publication of the design post, which will pin the registered repo commit,
before main-experiment collection — pilots
have already run and revised the plan (full detail in [docs/PLAN.md](docs/PLAN.md)):

- **Standalone and public.** No dependency on private infrastructure: a
  reader with one API key and this repository can rerun the committed
  pilots, and will be able to rerun the main experiment once its runner
  and prompts land here.
- **Non-agentic and fully pinned.** Reviews are plain API calls with file
  content inlined; versioned model IDs, prompts, temperatures, and target
  commit SHAs ship with each run's artifacts so every condition sees
  byte-identical input (main-experiment prompts and runner are not yet in
  the repo).
  (This deliberately diverges from the ad-hoc practice described above,
  which uses agentic harness sessions; the writeup says so.)
- **Within-subject everywhere.** One bug corpus; every condition runs
  against every bug; all comparisons are paired per bug.
- **Pre-registered claim structure.** The design post is written before
  collection and doubles as the timestamped pre-registration. Reviewer
  panels are composed after the fact from independent per-model reviews,
  which creates a combinatorial fishing surface; the pre-registered
  estimands are therefore averages over panel compositions, never maxima,
  with a permutation test absorbing the multiplicity.
- **Recall is the single primary endpoint; false-discovery rate is a
  reported companion, never folded into a ranking.** A scalar combining
  them would need a false-positive cost ratio, and that exchange rate
  belongs to the reader's workflow, not to the experiment.
- **No data from work.** Work systems contributed casual observation only.
  All experiment data is generated fresh, on personal infrastructure,
  directly against provider APIs. Historical review data from the personal
  systems (a few hundred logged reviews) is likewise unusable as evidence —
  prompts and model versions drifted over the period — and appears in the
  writeup only as motivating anecdote.

## The corpus: two arms

- **Mined arm.** Real bugs from public OSS repositories: small,
  single-concern fix commits, with the buggy parent commit as the review
  target and curator-recorded bug-location spans as the answer key. Target
  is 30–50 vetted bugs. Contamination (old fix commits appearing in
  training data) is handled by preferring recent commits and analyzing for
  a recency effect rather than pretending the risk away.
- **Bug Factory arm.** The motivating observation is that in most non-trivial
  coding tasks given to agents, if you watch them work through them, they regularly
  write code, run tests, discover bugs, rewrite, ... until (hopefully) success.
  If we can auto generate spec and verifier pairs, at the right difficulty,
  then observing attempts to solve them is likely to not only produce bugs
  but corresponding fixes as well. Originally I thought the key here was noticing
  and recording the bugs but I now think it is the autogeneration of the spec
  and verifier pairs. First just generating them at scale, then having a
  realistic enough distribution. If it works it gives many more samples for
  testing all the hypotheses and the only examples for H1 because with
  mined bugs we don't know the author or if it was a model at all. The sample
  size was what I was thinking about first, but this also generates bugs that
  models could not have trained on. (Though they could resemble problems in training.)

## Status as of 2026-07

The main experiment has not yet run; there are no main-experiment results
in this repository. The factory pilots below have run, with their results
and data committed. What exists so far:

- The full design ([docs/PLAN.md](docs/PLAN.md), v1.3) and a pre-collection
  power simulation ([analysis/power_sim.py](analysis/power_sim.py)). The
  power sim shapes the claim structure: H3 reaches 0.87 power at N=50 but
  only 0.66 at N=30 under the assumed +15-point effect (per-bug t-test as a
  proxy for the planned mixed-effects model), so confirmatory status
  depends on the corpus reaching the top of its planned size range; H2 is estimation-framed (union-recall
  curves with bootstrapped intervals) unless pilot data improves the
  outlook; H1 is estimation-framed pending a factory arm.
- Corpus mining has produced roughly 330 candidate bugs; the manual
  curation pass — deliberately the long pole — is next.
- The first factory micro-pilot was a NO-GO for its exact recipe: 23 of 24
  implementer trajectories went one-shot to green, yielding one harvestable
  bug ([factory/pilot/SUMMARY.md](factory/pilot/SUMMARY.md)). The arm has
  pivoted to a reference-reject recipe — harvesting generator reference
  solutions that fail their own test suites. However the design space is
  large and I think I am more at risk of not knowing when to give up on the factory
  than of running out of new implementations to try. The three July
  follow-ups have since run (reports and data under `factory/pilot_*`):
  reference-reject proved conditionally viable — five usable bugs — but I
  declined the scale-up on cost (~$2.37/bug fully loaded against an informal
  ≤$1 bar, with an oracle-coherence blocker still open); the harder-tasks
  and algorithmic-depth predictions were both falsified (71/72 and 18/18
  one-shot).
- The design post was published on 2026-06-16
  ([Are two models better than one for reviews?](https://writingcommitmentdevice.substack.com/p/are-two-models-better-than-one-for)).
  It defers the power analysis to a follow-up post, which is not yet
  published. Drafts are kept out of the public repo.

## Relationship to model-collaboration-study

Same parent question as
[model-collaboration-study](https://github.com/abstractionlair/model-collaboration-study)
— when does heterogeneous multi-model collaboration beat the best single
model at matched compute? — pursued as a much narrower probe: code review
only, a real-bug corpus, weeks not months. This repository deliberately
shares no code with the study; standaloneness is the point. Findings here
feed back into the study's design.

