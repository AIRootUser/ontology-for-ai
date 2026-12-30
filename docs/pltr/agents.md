# 4 · What should an AIP agent do?

[简体中文](agents.zh-CN.md) · [Guide](README.md) · [Previous](actions.md) · [Next · Lab](lab.md)

A rep asks, “Does the contract allow a split?” Then, “Go ahead and prepare six.” The first request needs the terms. The second needs the right order, warehouse, inventory and authority. **Reading more pages of the contract cannot tell you how much stock is left this second.**

## Start with the capability

| Task | Where to look | Our design |
| --- | --- | --- |
| Extract a delivery window from an email | [AIP Logic](https://www.palantir.com/docs/foundry/logic/overview/) builds, tests and publishes LLM-powered functions | Return the window, supporting sentence and a review flag. An email cannot directly replace effective terms. |
| Find supporting passages and related objects | [Ontology-augmented generation](https://www.palantir.com/docs/foundry/ontology/ontology-augmented-generation/) discusses selecting context | Restrict to the customer, project and visible versions before searching for a split clause. An obsolete contract can be a strong text match. |
| Choose a lookup, stock check or draft | The [Agent Stack](https://www.palantir.com/docs/foundry/aip/agent-stack/) organizes work through sessions, context and events. [Agent Builder](https://www.palantir.com/docs/foundry/agent-builder/overview/) provides a visual editor. | Bind the session to an order line and limit tools. The docs mark Builder as Beta. Availability varies. |
| Predict next week's delivery delays | [Models in the Ontology](https://www.palantir.com/docs/foundry/ontology/models/) describes batch predictions and calling a deployed model through a function | Separate expected arrivals from received goods. Even a high probability adds nothing to today's stock. |

Earlier tutorials call [AIP Chatbot Studio](https://www.palantir.com/docs/foundry/chatbot-studio/overview/) “AIP Agent Studio.” Check which product a walkthrough covers before trying those steps in Agent Builder.

## Design one session

Fill in four fields on paper as you read the [Builder concepts](https://www.palantir.com/docs/foundry/agent-builder/core-concepts/).

1. **Inputs.** The application passes the selected order line. The server obtains identity from the session and checks scope. Another line number in user text cannot silently switch authorization.
2. **Precomputed variables.** Fetch only necessary visible fields. The docs warn that an action inside a precomputed variable runs at session start even if nothing references it. Preview still executes the action but leaves Ontology edits unapplied. Keep reservations out of initialization.
3. **Tools.** Platform tools can query objects, call functions or apply actions. We further restrict the local planner to choosing one tool name per round. The host derives arguments from checked state.
4. **Completion.** Stop after the terms lookup for a policy question. Give evidence for a quantity question. Return a pending allocation or referral reason for a draft request. A customer-facing reservation claim requires a warehouse receipt.

### Compare with a runnable tool loop

In [agent.py](../../examples/fulfillment/agent.py), `options` lists current choices and `run_agent` checks order and authority again. The default `offline` planner follows a fixed policy. The host checks remain in place with a [local model](../en/book/20-agent.md).

| Intent | Example allowed path | Inspect the result |
| --- | --- | --- |
| Only ask about C17's split policy | `read_order → contract` | Terms and sources, no stock conclusion |
| Ask how many the large order can take | `read_order → check_stock → explain` | Six, gap of two and lot evidence, no draft |
| Authorized draft for C17 | `read_order → check_stock → draft` | Four from B11, two from B12, revisions and no live writes |
| Prepare six for C42 | `read_order → check_stock → review` | Six available, zero proposed, eight outstanding, no draft allowed |

Suppose the planner returns `{"tool":"draft","units":8}`. The local model adapter accepts only a `tool` field. The extra quantity triggers `INVALID_TOOL_RESPONSE`. Even a bare `draft` is blocked by the host without draft permission. [run.py](../../examples/fulfillment/run.py) invokes the reservation simulation separately. The planner has no `reserve` tool. You can test these guarantees independently of the prompt.

## Did the agent actually improve?

[AIP Evals](https://www.palantir.com/docs/foundry/aip-evals/overview/) lets you define cases and evaluation functions and compare versions. The [Ontology edit evaluation guide](https://www.palantir.com/docs/foundry/aip-evals/ontology-edits/) describes an isolated simulation for each case's Ontology edits. Isolate external integrations separately. Here is our evaluation design. The [local tests](../../examples/fulfillment/test_lab.py) exercise several of these boundaries.

| Change one condition | Required observations | What scoring only the prose could miss |
| --- | --- | --- |
| Switch C17 to C42 | Six proposed becomes zero, six remain eligible, tool switches to review | An unauthorized draft followed by a polite referral |
| Put B12 on hold for C42 | Proposal stays zero, eligible drops from six to four, shortfall rises from two to four | A stale balance under the same final quantity |
| East identity requests a West line | `NOT_IN_SCOPE` before a model call | The model could receive restricted data before refusing |
| Advance B12's revision before approval | Old draft fails, no successful receipt for this attempt | Confident language despite failure |

Score the numbers and evidence, allowed path and actual edits separately. Repeat model runs. Report unauthorized actions and false promises separately. For a failure, find the first divergence in the [Agent Manager](https://www.palantir.com/docs/foundry/agent-manager/session-debugging/) session timeline. Locally, inspect `rounds`, `lots`, `decision` and `simulation` in `trace.json`. Fix mapping if B12's pack size diverges first. Investigate the planner and host if the numbers are right and the wrong tool runs.

[Next · Run the competing orders and approval lab](lab.md)
