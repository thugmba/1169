---
name: expense-checker
description: Checks Pearl Lane Tea staff expense claims in a CSV file against the company expense policy and lists every claim that breaks a rule. Use when asked to check, audit, or review expense claims or reimbursements. Don't use for sales data or customer messages.
---

# Expense checker

Answer in English, in the chat. Do not change the CSV file or the policy file.

## Steps

1. Read the policy in `references/expense_policy.md` (in this skill's folder). Use only these rules. Do not use rules from other companies or from general knowledge.
2. Read the claims CSV file that the user names.
3. Check every claim against every rule. One claim can break more than one rule.
4. If a rule needs information that is missing or unclear in the claim, put the claim in "Cannot decide". Do not guess.

## Output format

Write exactly these three parts:

**A. Problem claims**, as a table: Claim ID | Employee | Amount (NT$) | Problem | Rule number(s)

**B. Cannot decide**, as a table: Claim ID | Employee | What information is missing

**C. Summary**, as four lines:
- Claims checked: [number]
- Problem claims: [number]
- Total amount of problem claims: NT$[number]
- Cannot decide: [number]

Do not list claims that follow all the rules.

## Skill tag (for class testing)

End with one last line: [Skill used: expense-checker]
