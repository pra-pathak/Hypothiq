# DemoCart checkout · synthetic walkthrough

A fictional PM asks whether reducing checkout steps increases purchases within seven days. The locked plan uses all eligible assigned users, a 10% baseline, a 1 percentage point design MDE and a separately chosen 1 point practical threshold. At two-sided alpha 0.05, 80% power and equal allocation the planner returned 14,751 per arm. At 1,000 users per day the estimate is 30 enrollment days plus seven for observation. Simulator time runs at one assignment per minute, independently of that traffic assumption.

## Observed demonstration

The local v2 Benefit simulation used seed 42, 32,000 users and a true difference of four percentage points. The recorded run produced 1,551 purchases among 16,000 A users and 2,233 among 16,000 B users. The observed B minus A effect was 4.2625 percentage points. The 95% Newcombe interval was 3.5566 to 4.9690 points. Its lower bound exceeded one point. The signed one-sided checkout-error lower bound was −0.00582, above the −0.01 margin.

The engine returned CONSIDER_PHASED_ROLLOUT. The walkthrough records a human deferral to review cost and error monitoring. The second run injects an allocation mismatch, which leads to INVESTIGATE with no primary inference. The recording ends with deletion and offline method notes. No real test or rollout occurred.

These are generated test cases. The example deliberately uses one error guardrail. A real checkout evaluation would also require a separately specified cancellation/refund gate.
