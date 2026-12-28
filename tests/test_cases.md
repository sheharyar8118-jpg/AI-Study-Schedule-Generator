# Manual test cases

| # | Test | Input/action | Expected result |
|---|---|---|---|
| 1 | New account | Submit name, valid email, password of 8+ characters | Account is created; user can log in |
| 2 | Duplicate account | Sign up again using the same email | Helpful duplicate-email error appears |
| 3 | Add task | Enter subject, title, future deadline, positive hours, difficulty 1–5 | Task appears in task table |
| 4 | Invalid task | Leave title empty or enter zero hours / difficulty outside 1–5 | Validation error appears; invalid task is not saved |
| 5 | Generate/export | Add at least two pending tasks, save availability, generate schedule, export CSV | Seven-day plan appears with suggested times, tasks are prioritized, CSV downloads |
| 6 | Time-window validation | Set daily hours greater than the selected start/end time window | Availability is rejected with a helpful validation message |

Additional checks: mark a task complete and regenerate; completed tasks should not be scheduled. Log out and verify the dashboard redirects to login. Create two accounts and confirm each sees only their own tasks.
