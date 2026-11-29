# Adaptive Mixture-of-Experts research proposal

## Question

Can a small MoE model adapt selected experts to new tasks without degrading its existing capabilities?

This is a research hypothesis, not an implemented or demonstrated self-learning model.

## Initial design

- Learn the router, top-k expert selection, load balancing, expert capacity and residual connections.
- Train a small toy MoE on a controlled dataset with frozen baseline checkpoints.
- Compare frozen inference, supervised adaptation of selected experts and a parameter-efficient adapter approach.
- Train offline on a curated buffer; do not let arbitrary internet content or prompts directly overwrite production weights.
- Use held-out validation, replay data, regression checks, rollback checkpoints and explicit approval before promoting adapted weights.
- Evaluate routing distribution, task accuracy, retention, compute cost and expert utilisation.

## Risks

Inactive experts for one token may still be essential for other tasks. Uncontrolled online updates can introduce catastrophic forgetting, poisoning, routing collapse and unstable behaviour. Keep data and weight updates auditable and separate from production inference.

Start with a tiny experiment before attempting any frontier-sized model.
