# Bug report template

This is the structure I use to report a bug. A good bug report lets a developer reproduce the problem without asking any questions.

Each bug is logged as a separate issue on the team's board (for example GitHub Issues, Jira or Azure Boards), using these fields.

---

## Template

**Title:** _[short and specific: what is wrong, and where]_

| Field | Value |
| --- | --- |
| ID | _[e.g. BUG-001]_ |
| Site / page | _[URL of the page]_ |
| Severity | _[Critical / High / Medium / Low]_ |
| Environment | _[browser and version, operating system, date]_ |
| Test user / data | _[e.g. which user account or input was used]_ |

**Steps to reproduce**

1. _[Go to ...]_
2. _[Click ...]_
3. _[Enter ...]_

**Expected result:** _[what should happen]_

**Actual result:** _[what really happens]_

**Evidence:** _[screenshot, short screen recording or log]_

**Notes:** _[how often it happens, a workaround, related bugs]_

---

## How to choose the severity

| Severity | Meaning | Example |
| --- | --- | --- |
| Critical | The main function is blocked, or data is lost or exposed | Nobody can complete a checkout |
| High | An important function is wrong, with no easy workaround | The order total is calculated wrong |
| Medium | A function works badly, but there is a workaround | Sorting does not work, but the user can scroll |
| Low | A cosmetic problem | A typo, or a misaligned button |

---

## Tips for a good report

- **One bug per report.** Two problems in one report get lost.
- **A specific title.** "Checkout broken" is vague; "Checkout: Continue button does nothing when the postal code has a space" is clear.
- **Exact steps.** Write them so someone who has never seen the app can follow them.
- **Facts, not opinions.** Describe what happens, not who is to blame.
- **Check it reproduces** before reporting: try it at least twice.