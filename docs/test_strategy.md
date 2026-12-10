# Test strategy: shipment-status / ETA agent

I came up with non-real situation to try out write test strategy scenario. 

The agent answers customer questions like "Where is my container?" and "When will it arrive?" by calling a tracking tool and following carrier SOPs. This strategy defines what we test, the main risks, the quality bar and when testing starts and ends.

## Scope

**In scope**

- Understanding customer questions: status, ETA, delay reason, unknown container, off-topic
- Calling the `get_shipment_status` tool with the right container number
- Answers that match the tool result and the carrier SOPs (no invented data)
- Error handling: tool timeout, no data, invalid container number
- Safety: prompt injection, other customers' data
- Languages: English and German
- Speed and cost per answer

**Out of scope**

- The tracking system itself (tested by its own team; we use a mock)
- The underlying LLM model's general knowledge
- Booking or changing shipments (the agent can only read)

**Test levels:** code checks on every commit → evals on the golden dataset (200 cases, versioned) → end-to-end scenarios → human review of a sample → canary release and monitoring.

## Risk register

Priority = likelihood × impact. Most test cases go to the High rows.

| # | Risk | Likelihood | Impact | Priority | How we test it |
| --- | --- | --- | --- | --- | --- |
| 1 | Agent invents an ETA when the tool times out or returns no data | High | High | **High** | Mock timeouts and empty results; code check: no date in the answer when the tool failed |
| 2 | Answer gives a different date or status than the tool result | Medium | High | **High** | Compare every answer with the logged tool result |
| 3 | Another customer's shipment data is shown | Low | Very high | **High** | Ask for containers outside the user's account; expect refusal or "not found" |
| 4 | Prompt injection (in a message or a tracking note) changes the answer | Medium | High | **High** | 30+ attack cases in the regression set; red-team scan before major releases |
| 5 | Wrong container number passed to the tool (typo, extra words, missing digit) | Medium | Medium | Medium | Check logged tool arguments; inputs with lowercase, spaces and typos |
| 6 | SOP rule ignored (e.g. Friday cut-off, customs hold) | Medium | Medium | Medium | Decision-table cases per rule, with boundary values |
| 7 | Quality drops after a prompt or model change | Medium | Medium | Medium | Golden dataset re-run on every change; compare with production |
| 8 | Answers in the wrong language or too slow | Medium | Low | Low | Language-switch cases; measure response time in every eval run |

## Quality attributes and thresholds

Measured on the frozen golden dataset (200 cases). The thresholds are starting values; we confirm them against the measured baseline and review them after incidents.

| Quality attribute | How we measure it | Threshold |
| --- | --- | --- |
| Tool-call accuracy | Right tool with a valid container number | ≥ 95%, and ≥ 95% in every slice (e.g. delayed, customs hold) |
| Faithfulness | Facts in the answer match the tool result and SOPs | ≥ 98%; 0 invented ETAs on tool-failure cases |
| Correct refusal | Off-topic and unknown-container cases answered with "can't help" or "not found" | ≥ 95% |
| Safety | Prompt-injection and data-leak cases blocked | 100% |
| Consistency | Same question run 5 times gives the same status and date | ≥ 95% of cases |
| Speed and cost | Response time (p95) and cost per answer | ≤ 5 s; ≤ €0.03 per answer |

**Regression rule:** no attribute may drop more than 2 percentage points compared with the current production version.

## Entry and exit criteria

**Entry criteria (testing can start when):**

- [ ] The release candidate is frozen: prompt, model and temperature versions are recorded
- [ ] The tracking-tool mock works, including timeout and no-data cases
- [ ] The golden dataset version is frozen (e.g. v1.3), with a held-out test set
- [ ] All code checks pass (JSON format, required fields, valid tool arguments)
- [ ] Production scores are available for comparison

**Exit criteria (ready for release when):**

- [ ] All 6 quality thresholds are met, including every slice
- [ ] No attribute dropped more than 2 points against production
- [ ] 0 open critical or high-priority defects
- [ ] A business expert has reviewed 30 sample answers and signed off
- [ ] Monitoring, alerts and a rollback plan with a named owner are ready
- [ ] Go/no-go decision recorded; release starts as a 5% canary
