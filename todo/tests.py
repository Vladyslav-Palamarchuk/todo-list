from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from todo.models import Tag, Task

TASK_LIST_URL = reverse("todo:task-list")
TASK_CREATE_URL = reverse("todo:task-create")
TAG_LIST_URL = reverse("todo:tag-list")
TAG_CREATE_URL = reverse("todo:tag-create")


class ModelAndSortingTests(TestCase):
    def test_tag_str(self):
        tag = Tag.objects.create(name="work")
        self.assertEqual(str(tag), "work")

    def test_task_str(self):
        task = Task.objects.create(content="Important task description")
        self.assertEqual(str(task), task.content[:30])

    def test_task_smart_ordering(self):
        task_done = Task.objects.create(content="Done task", is_done=True)
        task_not_done = Task.objects.create(
            content="Not done task", is_done=False
        )

        tasks = list(Task.objects.all())
        self.assertEqual(tasks[0], task_not_done)
        self.assertEqual(tasks[1], task_done)

    def test_deadline_handling(self):
        deadline_date = timezone.now()
        task = Task.objects.create(
            content="Task with deadline",
            deadline=deadline_date,
        )
        self.assertEqual(task.deadline, deadline_date)


class TaskAndTagCrudTests(TestCase):
    def test_create_tag_post(self):
        response = self.client.post(TAG_CREATE_URL, data={"name": "home"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Tag.objects.filter(name="home").exists())

    def test_create_task_post(self):
        response = self.client.post(
            TASK_CREATE_URL, data={"content": "New task"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(content="New task").exists())

    def test_delete_task_post(self):
        task = Task.objects.create(content="Delete me")
        delete_url = reverse("todo:task-delete", kwargs={"pk": task.id})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(id=task.id).exists())

    def test_delete_tag_post(self):
        tag = Tag.objects.create(name="temporary")
        delete_url = reverse("todo:tag-delete", kwargs={"pk": tag.id})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Tag.objects.filter(id=tag.id).exists())


class ToggleTaskStatusTests(TestCase):
    def setUp(self):
        self.task = Task.objects.create(
            content="Task for toggle", is_done=False
        )
        self.toggle_url = reverse(
            "todo:toggle-task-status",
            kwargs={"pk": self.task.id},
        )

    def test_toggle_task_status_via_post(self):
        response = self.client.post(self.toggle_url)
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_done)

        response = self.client.post(self.toggle_url)
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertFalse(self.task.is_done)

    def test_toggle_status_get_forbidden(self):
        response = self.client.get(self.toggle_url)
        self.assertEqual(response.status_code, 405)

    def test_toggle_status_not_found(self):
        invalid_url = reverse("todo:toggle-task-status", kwargs={"pk": 99999})
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)
