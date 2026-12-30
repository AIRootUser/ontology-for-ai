# 3 · Does clicking Approve reserve stock?

[简体中文](actions.zh-CN.md) · [Guide](README.md) · [Previous](data.md) · [Next · Agents](agents.md)

At 2:00 a rep sends the customer a screenshot that says “Approved.” At 2:01 the warehouse reports no reservation request. Both statements could be true. Investigate approval and reservation as two separately verifiable facts.

## Sketch an approval screen

[Object Views](https://www.palantir.com/docs/foundry/object-views/overview/) bring together one object's properties, related objects and applications. [Workshop](https://www.palantir.com/docs/foundry/workshop/overview/) lets you build operational applications using object data, functions and actions. Sketch three areas for an order queue.

| Area | What you see for SO-1042/10 | Why it matters |
| --- | --- | --- |
| Queue | Visible lines, customer, state and data time | Bind the selection to the right draft. |
| Evidence | Eight requested, splits allowed, four from B11, two from B12 and reasons for both exclusions | The reviewer can challenge the two-unit gap. |
| Controls | Submit, approve, reject and receipt status according to role | Keep “awaiting warehouse confirmation” distinct from “reserved.” |

Have your own web app? Manage an [Ontology SDK (OSDK)](https://www.palantir.com/docs/foundry/ontology-sdk/overview/) application in Developer Console and use a typed client to read objects and call actions. For the same line, compare identity, access, proposal and denial reasons with Workshop. Installing a client still requires an accessible backend, app configuration and authorization. The operation names below are our design.

## Turn the button into a testable contract

A [function](https://www.palantir.com/docs/foundry/functions/overview/) packages computation. We choose a read-only `evaluate(line)` returning eligible quantity, proposal, exclusions and versions. Functions can participate in edits too. An [action type](https://www.palantir.com/docs/foundry/action-types/overview/) defines the edits and associated behavior for one submission.

| Component | Our proposed `ApproveDraft` |
| --- | --- |
| Parameters | Draft ID, revision seen by the reviewer and a comment. Obtain identity from trusted context. |
| [Submission criteria](https://www.palantir.com/docs/foundry/action-types/submission-criteria/) | Reviewer belongs to this warehouse's approval group, draft is pending and reviewer differs from submitter. |
| Recalculation | Recheck current terms, lots, access and allocations. Return the draft if quantity, eligibility or versions changed. Never silently change six to five. |
| Object edits | Record approval, actor, time and approved revision. Create a pending request. |
| External effect | A separate worker submits a stable request ID to the WMS. Mark reserved only after reconciling a successful receipt. |

Simple changes can use action rules. Consider a [function-backed action](https://www.palantir.com/docs/foundry/action-types/function-actions-overview/) for checking several lines, validating a total and generating related edits. Our separation of duties and pending request require implementation and configuration.

**Test access beyond the screen.** Have an East rep request approval directly despite a hidden button. The service should refuse. An East supervisor trying to approve a West line should also stop. Use [object and property policies](https://www.palantir.com/docs/foundry/object-permissioning/managing-object-security/) for visible records and fields. Check access to relevant types, sources and submission criteria under [action permissions](https://www.palantir.com/docs/foundry/action-types/permissions/). Row and column read restrictions do not automatically protect what gets written. Inspect notifications, logs and outbound payloads for sensitive terms.

## Two webhook timelines

A webhook sends an HTTP request to another system. If you use an action's built-in [webhooks](https://www.palantir.com/docs/foundry/action-types/webhooks/), choose when the call happens.

| Mode | Order of operations | What failure means |
| --- | --- | --- |
| Writeback | External call before object changes | A failed call stops further changes and shows an error. If the response was lost after delivery, check the external system. |
| Side effect | Object changes before the external call | The user may already see success and will not learn of external failure from that message. Useful for asynchronous notifications. |

**An action's transaction has a boundary.** A second system may not roll back with it. Our design keeps the request `PENDING` until a WMS receipt justifies `RESERVED`. After a timeout, look up the original request ID. Retry under the agreed protocol only if the receiver deduplicates requests. Reject the same ID with different allocations. The WMS must recheck stock and revisions at the point of mutation. Two reviewers could pass earlier checks concurrently.

**Test safely.** In an isolated environment, use the form preview for an [action test run](https://www.palantir.com/docs/foundry/action-types/test-run/), enter sample parameters and inspect proposed edits and execution details. Test runs skip post-application side effects and leave Ontology edits unapplied. After confirmation, calls required to compute the result can still run, including writeback webhooks and functions accessing external resources. Use mock endpoints and check all destinations first.

## Investigate the opening incident

1. If configured, check the [action log](https://www.palantir.com/docs/foundry/action-types/action-log/) for a successful submission, actor and draft revision. Check execution records separately for failed attempts. Use edit history for the full history of object edits.
2. Locate the request ID for this revision. If you find only an approval, check whether the worker picked up the request. For a side effect webhook, inspect delivery.
3. Query the WMS by the same request ID. Reconcile a missing local receipt if it succeeded. Invalidate and recompute after a version conflict. While the result is unknown, show “awaiting confirmation.”

<details>
<summary>Try it · Four pieces have been deducted from B11 when B12 fails a version check. What should remain?</summary>

Both lines must succeed together here. With one warehouse transaction, roll back our change to B11 and keep the competitor's change. Lesson 5 demonstrates this. If a real API only processes one lot at a time, design a release procedure, reconciliation and human handling of partial success.

</details>

[Next · Which tools should the agent have?](agents.md)
