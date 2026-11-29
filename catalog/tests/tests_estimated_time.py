from django.test import override_settings
from rest_framework.test import APITestCase

from authentication.models import User
from catalog.models import Classroom, ClassroomInstructor, Project
from enrollments.models import Enrollment


@override_settings(SECURE_SSL_REDIRECT=False)
class TaskEstimatedTimeTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.instructor = User.objects.create_instructor(
            "teacher@example.com", "password"
        )
        student = User.objects.create_student("student@example.com", "password")
        cls.classroom = Classroom.objects.create(title="Networking")
        ClassroomInstructor.objects.create(
            classroom=cls.classroom, instructor=cls.instructor, added_by=cls.instructor
        )
        cls.project = Project.objects.create(title="Basics", classroom=cls.classroom)
        cls.enrollment = Enrollment.objects.create(
            classroom=cls.classroom, student=student
        )

    def create_task(self, **fields):
        self.client.force_authenticate(self.instructor)
        response = self.client.post(
            "/catalog/tasks",
            {
                "title": "Read a packet trace",
                "project_id": self.project.pk,
                "description": "Identify the request.",
                "task_type": "NEUTRAL",
                "difficulty": "BEGINNER",
                "acceptance_criteria": {},
                **fields,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def student_estimate(self):
        self.client.force_authenticate(self.enrollment.student)
        response = self.client.get(f"/enrollments/{self.enrollment.pk}")
        self.assertEqual(response.status_code, 200, response.data)
        return response.data["classroom"]["projects"][0]["tasks"][0][
            "estimated_minutes"
        ]

    def test_instructor_can_set_and_clear_estimate_seen_by_student(self):
        task = self.create_task(estimated_minutes=20)
        self.assertEqual(self.student_estimate(), 20)

        self.client.force_authenticate(self.instructor)
        url = f"/catalog/classrooms/{self.classroom.pk}"
        classroom = self.client.get(url).json()
        task_in_classroom = classroom["projects"][0]["tasks"][0]
        self.assertEqual(task_in_classroom["id"], task["id"])
        self.assertEqual(task_in_classroom["estimated_minutes"], 20)
        task_in_classroom["estimated_minutes"] = 30
        response = self.client.put(url, classroom, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.student_estimate(), 30)

        self.client.force_authenticate(self.instructor)
        task_in_classroom.pop("estimated_minutes")
        response = self.client.put(url, classroom, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.student_estimate(), 30)

        self.client.force_authenticate(self.instructor)
        task_in_classroom["estimated_minutes"] = None
        response = self.client.put(url, classroom, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertIsNone(self.student_estimate())

    def test_task_created_without_estimate_has_no_student_estimate(self):
        self.create_task()
        self.assertIsNone(self.student_estimate())

    def test_invalid_estimates_are_rejected_and_previous_value_is_preserved(self):
        self.create_task(estimated_minutes=20)
        url = f"/catalog/classrooms/{self.classroom.pk}"
        classroom = self.client.get(url).json()
        for value in (0, -1, 1.5):
            with self.subTest(value=value):
                classroom["projects"][0]["tasks"][0]["estimated_minutes"] = value
                response = self.client.put(url, classroom, format="json")
                self.assertEqual(response.status_code, 400, response.data)
                self.assertIn(
                    "estimated_minutes",
                    response.data["errors"]["projects"][0]["tasks"][0],
                )
        self.assertEqual(self.student_estimate(), 20)
