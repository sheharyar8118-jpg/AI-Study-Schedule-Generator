import unittest
from datetime import date, timedelta
from app import priority_score, generate_schedule


class PlannerTests(unittest.TestCase):
    def test_urgent_task_scores_higher(self):
        today = date.today()
        urgent = {"due_date": today.isoformat(), "difficulty": 2, "duration": 1}
        later = {"due_date": (today + timedelta(days=20)).isoformat(), "difficulty": 2, "duration": 1}
        self.assertGreater(priority_score(urgent), priority_score(later))

    def test_schedule_respects_daily_capacity(self):
        tasks = [
            {"subject": "AI", "title": "Task A", "due_date": date.today().isoformat(),
             "duration": 4, "difficulty": 4, "status": "Pending"},
            {"subject": "OS", "title": "Task B", "due_date": date.today().isoformat(),
             "duration": 3, "difficulty": 3, "status": "Pending"}
        ]
        result = generate_schedule(tasks, 2)
        first_day = date.today().isoformat()
        self.assertLessEqual(sum(x["hours"] for x in result if x["day"] == first_day), 2)

    def test_schedule_uses_preferred_time_window(self):
        task = {"subject": "AI", "title": "Revision", "due_date": date.today().isoformat(),
                "duration": 2, "difficulty": 3, "status": "Pending"}
        result = generate_schedule([task], 2, "18:00", "21:00")
        self.assertEqual(result[0]["start_time"], "18:00")
        self.assertEqual(result[0]["end_time"], "20:00")

    def test_completed_tasks_are_not_scheduled(self):
        task = {"subject": "AI", "title": "Done", "due_date": date.today().isoformat(),
                "duration": 1, "difficulty": 2, "status": "Completed"}
        self.assertEqual(generate_schedule([task], 2), [])


if __name__ == "__main__":
    unittest.main()
