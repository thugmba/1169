---
name: sales-brief
description: Turns a Pearl Lane Tea monthly drink sales CSV file into a one-page HTML sales brief with totals, a gross profit bar chart, and three insights. Use when asked for a sales brief, a monthly sales summary, or a sales report from a sales CSV file. Don't use for expense claims or customer messages.
---

# Sales brief

Answer in English. Do not change the CSV file. Save the brief in the `output` folder of the workspace.

## Step 1: Choose the method

Check if Python is installed: run `python --version`. If that fails, run `python3 --version`.

- If Python works, use the **Script method**.
- If Python is not found, use the **Template method**. Do not install Python.

## Step 2a: Script method

Run this command from the workspace folder (use `python3` if that is the command that worked):

`python .agents/skills/sales-brief/scripts/make_brief.py <csv file> output/sales_brief_<month>.html`

The script calculates all numbers and builds the chart. Do not change its numbers.

## Step 2b: Template method

1. Read the CSV file. For each drink, calculate:
   - Revenue = cups_sold × price_ntd
   - Gross profit = cups_sold × (price_ntd − ingredient_cost_ntd)
   - Margin = gross profit ÷ revenue, as a percent with 1 decimal
2. Show these numbers in the chat as a table, so the user can check them.
3. Copy `resources/brief_template.html` (in this skill's folder) to `output/sales_brief_<month>.html`.
4. In the copy, replace every placeholder in double curly brackets except INSIGHTS. Follow the example rows in the template comments. Write money as NT$ with commas, for example NT$94,500.

## Step 3: Insights (both methods)

In the HTML file, replace the INSIGHTS placeholder with exactly 3 list items (`<li>...</li>`):

1. The drink with the highest gross profit, with its number.
2. The drink with the lowest margin, with its number.
3. One question for the owner that the data cannot answer.

Use only numbers that are in the brief.

## Step 4: Tell the user

In the chat, write:
- Method: Script or Method: Template
- The file path of the brief
- Total revenue, total gross profit, and the drink with the highest gross profit

## Skill tag (for class testing)

End with one last line in the chat: [Skill used: sales-brief]
