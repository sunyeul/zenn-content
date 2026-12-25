---
name: research-experiment
description: Design or run a controlled comparison, build a reproducible notebook, reproduce a numerical result or test a research hypothesis. Skip topic selection, proof-only tasks and read-only reviews.
---

# From a claim to a reproducible comparison

Respect the requested scope. For a plan, give the design. For an implementation or replication, inspect existing artifacts, implement and run what is feasible, and identify any unexecuted part. Do not assume permission to publish, use a paid service or upload data.

## Design a test that can change the answer

- State the claim and the decision it informs. Select a simple baseline or an exact reference, the unit of comparison, the metric and a result that would change the decision. Choose a threshold from the task or label it as a proposal.
- Match inputs, information access, budgets and evaluation data unless one is the treatment. If several factors changed together, compare components separately or limit attribution to the combined change.
- Prefer a small case with a known answer when debugging. Include a negative control when a positive result could be spurious. State what would justify moving to a larger dataset or more complex method. Honor requests for a specific dataset or scale.
- Keep model selection separate from final evaluation. For time series, respect information available at prediction time. Account for shared observations in rolling windows and repeated folds. Report the variability of the relevant independent units, or keep results descriptive when dependence is unresolved.

## Preserve the comparison

For an approximate update, first replay identical assignments against the exact update to isolate numerical error. Then, if end-to-end behavior is at issue, let each method choose its assignments and compare final loss and assignment changes separately. A small error in the replay does not establish similar trajectories.

Record data origin and version, preprocessing, splits, seeds, environment, commands, budget and metric definitions as appropriate. Keep a checkable path from raw results to reported numbers. For a notebook, restart and execute in order when feasible. Distinguish fresh output from saved output. Never silently substitute synthetic data for unavailable observations.

Return the comparison with denominators, failed runs, uncertainty and limits where relevant. Include how to reproduce it, what was actually run, what remains unknown and the smallest follow-up that would resolve it. A negative result is a valid outcome.
