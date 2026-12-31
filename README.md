# Ontology for AI

**English** · [简体中文](README.zh-CN.md)　|　[Lesson 1](docs/en/book/01-why-ontology.md) · [Run the lab](#try-the-lab) · [Connect a local model](docs/en/book/20-agent.md) · [Palantir explained](docs/pltr/README.md) · [Full curriculum](#curriculum)

**Two customers each order eight F7 filters from the same warehouse. Why should an AI agent propose six for one customer and zero for the other?**

You're building an assistant for a sales desk. East reports 21 free units. After you exclude a quarantined lot and a different specification, six qualify. The agent still needs the delivery terms for each order.

| Order line | Customer terms | Eligible units | Proposal | Still to arrange |
| --- | --- | ---: | --- | ---: |
| `SO-1042/10` | C17 accepts split deliveries | 6 | **PARTIAL** · Draft six for approval | 2 |
| `SO-1043/10` | C42 requires one delivery | 6 | **REVIEW** · Propose zero and refer the order for review | 8 |

The agent evaluates each order independently against the same snapshot. **Both orders are two units short. Only one allows a partial delivery.**

**What does the ontology contribute?** The warehouse records lot B12 as `CERTIFIED`. A sales rep knows that every certified lot has been released. We write that general rule into the [ontology](examples/fulfillment/model.ttl) so the program can infer that B12 has been released. After checking specifications, counting units and applying the contract, the agent can trace each number to its source.

**Try a prediction before installing anything.** The six eligible filters come from B11 (four) and B12 (two). Suppose quality control puts B12 on hold. No stock moves and both contracts stay the same. What should the agent propose for each customer?

<details>
<summary>Check your prediction and trace the change</summary>

East still has 21 free units. Only B11's four now qualify. C17 can take **four**. C42 still needs all eight together, so the proposal stays at **zero**. The shortfall grows from two to four for both customers. The same proposal can hide a change in stock eligibility.

To verify this after setup, copy [the data folder](examples/fulfillment/data) to `hold-lab` at the repository root. In `hold-lab/wms.csv`, change only B12's `CERTIFIED` to `HOLD`. Add `--data hold-lab` after `run.py` in both commands below. Check the B12 row for `release unproven`.

</details>

## Try the lab

[Download the whole project as a ZIP](https://github.com/AIRootUser/ontology-for-ai/archive/refs/heads/main.zip) and extract it. Open a terminal in the folder that contains **both** `requirements.txt` and `examples/`. GitHub's **Download raw file** on this page saves only the README.

The lab uses Python 3.12, synthetic records and a fixed offline policy for choosing tools. After setup you can run it without a network connection, API key, model server or graph database.

**macOS or Linux**

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
~~~

**Windows PowerShell**

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

**Check the environment.** Run `python --version` in the same terminal. Expect `Python 3.12.x`. If the first command was missing, try `python3 --version` and `python --version`. Replace the part before `-m venv` with whichever command reports 3.12 and rerun both lines. If neither does, install Python 3.12 first.

Install the dependencies once, then run the same [fulfillment program](examples/fulfillment/run.py) twice, changing only the order line.

~~~sh
python -m pip install -r requirements.txt
~~~

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang en
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
~~~

Look for one of these lines in each run.

~~~text
PARTIAL available 6 shortfall 2 proposed 6 remaining 2
REVIEW available 6 shortfall 2 proposed 0 remaining 8
~~~

The first tool trace ends in `draft`, with four units from B11 and two from B12. The second ends in `review` with **no draft**. Neither run reserves stock. Try `SO-1044/10` in the first command. That customer requests only three units, so the entire order line can be filled.

## Pick a starting point

- **New to ontologies?** Work through the two orders on paper in [Lesson 1](docs/en/book/01-why-ontology.md). Change one contract field to test why the decision flips.
- **Curious about Palantir?** [Follow one order through Foundry and AIP](docs/pltr/README.md). Test how two correct drafts can overbook the same stock, without a Palantir account.
- **Building an agent?** Follow the [ontology](examples/fulfillment/model.ttl), [lot query](examples/fulfillment/lots.rq), [decision function](examples/fulfillment/pipeline.py) and [tool permissions](examples/fulfillment/agent.py). [Chapter 20](docs/en/book/20-agent.md) swaps the fixed policy for a local model. [Chapter 21](docs/en/book/21-approval.md) simulates a competing reservation during approval.
- **Integrating your own data?** Start with [Chapter 16](docs/en/book/16-business.md) and the [lab handbook](examples/fulfillment/README.md#english). Build the fulfillment project from an empty directory, onboard a new supplier and test releases, refusals and rollback.

<a name="curriculum"></a>

## Full curriculum

Start with the orders. Chapters 2–15 use a smaller community tool library to practice identity, relationships, inference and validation in isolation. Chapters 16–22 bring those skills back to the fulfillment system.

## Stage 1 · Concepts and modeling decisions

| Chapter | What you will learn to do |
| --- | --- |
| [1. Same stock, different contracts. What should the agent propose?](docs/en/book/01-why-ontology.md) | Trace 21 free units to six eligible ones and explain why only one order gets a draft |
| [2. Classes, individuals, properties, and axioms](docs/en/book/02-building-blocks.md) | Tell membership, subclass, relationships, and values apart |
| [3. Reason by looking for counterexamples](docs/en/book/03-thinking-in-models.md) | Decide what follows, what remains unknown, and which facts conflict |
| [4. Put the ontology in a system](docs/en/book/04-place-in-stack.md) | Give RDF, OWL, SPARQL, SHACL, and transactions their appropriate roles |
| [5. Design an ontology you can test](docs/en/book/05-design-method.md) | Write competency questions and examples that expose modeling mistakes |

## Stage 2 · RDF and OWL 2

| Chapter | What you will learn to do |
| --- | --- |
| [6.1. Write the meaning as RDF](docs/en/book/06-rdf-to-owl.md) | Read triples, IRIs, literals, blank nodes, and alternative OWL syntaxes |
| [6.2. When two catalogs say “drill”](docs/en/book/06b-catalogs.md) | Separate a term, a class and an item, then map concepts with SKOS |
| [7. Write your first OWL axioms](docs/en/book/07-core-owl.md) | Use hierarchies, disjointness, domain and range, and identity assertions |
| [8.1. Combine classes to select tools](docs/en/book/08-class-expressions.md) | Distinguish a proved negative from missing evidence |
| [8.2. Only branch sites or at least one branch site?](docs/en/book/08b-restrictions.md) | Compare 16 HermiT outcomes by changing four conditions |
| [8.3. Does one record mean exactly one item?](docs/en/book/08c-cardinality.md) | Establish lower and upper bounds separately |
| [8.4. How many distinct states are on the list?](docs/en/book/08d-enumeration.md) | Test a new name against an enumeration |
| [9. Design property chains and identity rules](docs/en/book/09-property-rules.md) | Use property characteristics, chains, and composite keys |
| [10.1. Datatypes, annotations, and ontology versions](docs/en/book/10-datatypes-metadata.md) | Define data ranges, document axioms, and manage imports and versions |
| [10.2. Reuse a model for observations](docs/en/book/10b-observations.md) | Read SOSA and compare two readings without losing the battery, unit or time |
| [11. Choose semantics, profiles, and tools](docs/en/book/11-semantics-tools.md) | Compare DL and Full and decide when EL, QL, or RL fits |
| [Stage 2 assessment · Repair an ontology](docs/en/book/11b-repair.md) | Distinguish consistency, satisfiability and both directions of a definition with HermiT |

## Stage 3 · Build and test

| Chapter | What you will learn to do |
| --- | --- |
| [12. Read the lab output](docs/en/book/12-capstone.md) | Establish the baseline before editing |
| [13.1. Query with SPARQL and validate with SHACL](docs/en/book/13-query-validation.md) | Compare results before and after inference and check asset codes. [Three rows and three registered tools. Why reject the report?](docs/en/book/13-query-validation.md#count-tools) |
| [13.2. Why did two loans turn into four?](docs/en/book/13b-weekly.md) | Count events and recover the latest borrowers, including ties |
| [13.3. How did a broken record pass validation?](docs/en/book/13c-contract.md) | Find missing targets and trace reports to a focus node, path and constraint |
| [14.1. Inspect reasoning in Protégé or the CLI](docs/en/book/14-protege.md) | Choose one route and identify a conflicting set of premises |
| [14.2. Which answers change after an edit?](docs/en/book/14b-regression.md) | Submit a query and shapes, then catch two regressions with controlled edits |
| [15. Capstone · Model and verify North Site](docs/en/book/15-north-site.md) | Deliver assertions, two query results, validation and counterexamples |

## Stage 4 · Enterprise ontologies, data and AI agents

Return to the two orders. Design the model, integrate four data sources, constrain tool calls and handle a stock change during approval. The [lab handbook](examples/fulfillment/README.md#english) covers both offline and local model routes using synthetic snapshots.

| Chapter | What you will learn to do |
| --- | --- |
| [16. One order, four sources of truth](docs/en/book/16-business.md) | Turn a vague request into decisions with owners and acceptance criteria |
| [17. Design identities, boundaries and axioms](docs/en/book/17-design.md) | Separate SKUs, specifications, lot balances and contract terms |
| [18. Map enterprise exports into a traceable graph](docs/en/book/18-integration.md) | Reconcile composite keys, units, snapshots and row-level provenance |
| [19. Why 21 free units yield a proposal for six](docs/en/book/19-decision.md) | Validate, infer, query and apply the delivery agreement |
| [20. Connect an AI agent to business tools](docs/en/book/20-agent.md) | Run a local model in two languages and inspect its tool choices |
| [21. From a proposal to a stock reservation](docs/en/book/21-approval.md) | Exercise a race, rollback and retry across the approval boundary |
| [22. Stage 4 project · Onboard a new supplier](docs/en/book/22-acceptance.md) | Extend the mapping and test results, access, evidence and rollback |

## Labs and appendices

Use the Python environment above and run these checks from the repository root. They cover the tool library, catalogs and observations, weekly reporting and fulfillment. The last suite tests contract restrictions, unauthorized calls, duplicate reservations and rollback.

~~~sh
python examples/tool-library/run.py --check
python examples/fieldwork/check.py
python examples/loans/check.py
python examples/fulfillment/test_lab.py
~~~

- [Illustrated Protégé walkthrough](docs/en/book/14-protege.md#gui) · [Complete OWL 2 DL example and HermiT checks](examples/owl2/README.md#english) · [Test your own query and shapes](docs/en/book/14b-regression.md)
- [Weekly report](examples/loans/report.html) · [Only vs. some](examples/owl2/restrictions.html). Choose **Download raw file** on GitHub and open the HTML locally.
- [Seven guided source readings](docs/en/book/field-guide.md) · [W3C OWL 2 Primer topic map](docs/en/book/coverage.md) · [Glossary](docs/en/book/reference.md)

**Have a counterexample?** Follow the [contributing guide](CONTRIBUTING.md) and share a minimal synthetic fixture. Tell us which fact changed, which answer should change and which must stay the same. Keep real orders and contracts private.

## Sources and licensing

The course and its examples are original, informed by the [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) and the specifications in the [reading guide](docs/en/book/reference.md). Course prose is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code, runnable examples and automation use the [MIT License](LICENSE). Linked third-party resources retain their own terms.
