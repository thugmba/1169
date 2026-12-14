---
name: deadline-planner
description: Turns a student's course announcements into a weekly plan with an assignments table, a plan, questions for the teacher, and this week's top 3. Use when asked to plan a week, organize homework, or make a schedule from course announcements. Don't use for work schedules or staff shifts.
---

# Deadline planner

Answer in English, in the chat. Do not create or change any files.

## Before you start

You need today's day (for example, "Today is Monday"). If the user did not give it, ask for it and stop. Do not guess.

## Output format

Write exactly these four sections:

1. **Assignments**, as a table: Course | Task | Due date | What to submit | Where to submit
2. **Plan**: for each task with a due date, the day to start and 2 or 3 small steps. Finish one day before the due date.
3. **Questions to ask the teacher**
4. **This week's top 3**, in order of due date

## Rules

- Use only the announcements the user gives.
- If a due date, what to submit, or where to submit is not in the announcements, write "Not stated" and add a question to section 3.
- Include tests and quizzes. Include only course work.
- Do not add anything that is not in the announcements, such as priority labels ("Urgent") or status ("In progress").
- For each task, estimate how many hours it needs, and plan the start day so that it finishes one day before the due date.

## Skill tag (for class testing)

End with one last line: [Skill used: deadline-planner]
