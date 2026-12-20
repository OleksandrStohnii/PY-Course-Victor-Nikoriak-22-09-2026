"""Тести проєкту: форми і шаблони (через HTTP) та шари selectors / services (без HTTP).

- LoginRequiredTests … SidebarContextTests — ходять на сторінки тестовим клієнтом.
- ServiceTests і SelectorTests — викликають функції напряму, як звичайний Python:
  ні URL, ні форми, ні шаблону. Це і є вигода шарів (docs/SELECTORS_AND_SERVICES.md).

Повне тестування проєкту (Selenium, покриття) — урок 42.

    python manage.py test
"""
import pathlib

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from . import selectors, services
from .forms import NoteForm
from .models import Note, Notebook, Tag


class NotesTestCase(TestCase):
    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")
        self.client.login(username="olena", password="pass-12345")


class LoginRequiredTests(TestCase):
    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("hello_app:note_list"))
        self.assertRedirects(response, "/accounts/login/?next=/notes/", fetch_redirect_response=False)


class CrispyFormTests(NotesTestCase):
    def test_form_page_renders_layout(self):
        html = self.client.get(reverse("hello_app:note_create")).content.decode()
        self.assertIn('id="note-form"', html)
        self.assertEqual(html.count("<fieldset"), 3)
        self.assertIn("Зберегти нотатку", html)

    def test_notebook_choices_are_filtered_by_user(self):
        Notebook.objects.create(user=self.olena, title="Робота")
        Notebook.objects.create(user=self.bob, title="Чуже")
        form = NoteForm(user=self.olena)
        self.assertEqual([nb.title for nb in form.fields["notebook"].queryset], ["Робота"])


class NoteCreateTests(NotesTestCase):
    def test_create_redirects_to_detail(self):
        response = self.client.post(reverse("hello_app:note_create"), {"title": "План", "priority": "2"})
        note = Note.objects.get(title="План")
        self.assertRedirects(response, reverse("hello_app:note_detail", args=[note.pk]))
        self.assertEqual(note.user, self.olena)

    def test_is_pinned_is_saved_on_create(self):
        self.client.post(reverse("hello_app:note_create"), {"title": "Важливе", "priority": "2", "is_pinned": "on"})
        self.assertTrue(Note.objects.get(title="Важливе").is_pinned)


class SidebarContextTests(NotesTestCase):
    def test_sidebar_is_in_every_page(self):
        Notebook.objects.create(user=self.olena, title="Робота")
        response = self.client.get(reverse("hello_app:note_list"))
        self.assertEqual([nb.title for nb in response.context["sidebar_notebooks"]], ["Робота"])


class ServiceTests(TestCase):
    """Бізнес-правила перевіряємо без HTTP: немає self.client, немає URL — лише виклик функції."""

    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")

    def test_create_note_ignores_foreign_tags(self):
        own = Tag.objects.create(user=self.olena, name="робота")
        foreign = Tag.objects.create(user=self.bob, name="чужий")
        note = services.create_note(user=self.olena, title="План", tag_ids=[own.id, foreign.id])
        self.assertEqual([tag.name for tag in note.tags.all()], ["робота"])

    def test_only_one_default_notebook(self):
        first = services.create_notebook(user=self.olena, title="Робота", is_default=True)
        second = services.create_notebook(user=self.olena, title="Дім", is_default=True)
        first.refresh_from_db()
        self.assertFalse(first.is_default)
        self.assertTrue(second.is_default)

    def test_cannot_share_todo_list_with_yourself(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ok, message = services.share_todo_list(todo, "olena")
        self.assertFalse(ok)
        self.assertEqual(message, "Не можна поділитись із собою.")
        self.assertEqual(todo.shared_with.count(), 0)

    def test_share_todo_list_with_unknown_user(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ok, message = services.share_todo_list(todo, "nobody")
        self.assertFalse(ok)
        self.assertEqual(message, "Користувача «nobody» не знайдено.")

    def test_todo_items_are_added_to_the_end(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        first = services.add_todo_item(todo, text="Купити молоко")
        second = services.add_todo_item(todo, text="Полити квіти")
        self.assertEqual([first.order_position, second.order_position], [1, 2])


class SelectorTests(TestCase):
    """Selectors теж тестуються напряму: що повернули і скількома запитами."""

    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")

    def test_get_user_notes_returns_only_own_not_archived(self):
        services.create_note(user=self.olena, title="Моя")
        services.create_note(user=self.bob, title="Чужа")
        archived = services.create_note(user=self.olena, title="Стара")
        services.archive_note(archived)
        notes = selectors.get_user_notes(self.olena)
        self.assertEqual([note.title for note in notes], ["Моя"])

    def test_get_user_notes_has_no_n_plus_one(self):
        work = services.create_notebook(user=self.olena, title="Робота")
        tag = Tag.objects.create(user=self.olena, name="python")
        for number in range(5):
            services.create_note(user=self.olena, title=f"Нотатка {number}", notebook=work, tag_ids=[tag.id])
        # 2 запити на будь-яку кількість нотаток: нотатки + записники (JOIN) і всі теги одним запитом
        with self.assertNumQueries(2):
            for note in selectors.get_user_notes(self.olena):
                str(note.notebook)
                list(note.tags.all())

    def test_shared_todo_list_is_visible_to_guest_only(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ivan = User.objects.create_user("ivan", password="pass-12345")
        services.share_todo_list(todo, "bob")
        self.assertEqual(selectors.get_todo_list_detail(self.bob, todo.pk), todo)
        self.assertIsNone(selectors.get_todo_list_detail(ivan, todo.pk))


class AccessRuleTests(NotesTestCase):
    """Правило «хто бачить об'єкт» живе в selectors, а views лише відповідають 404."""

    def test_list_shared_with_two_users_opens_for_owner(self):
        # раніше: .get() з умовою «власник АБО shared_with» повертав список двічі → 500
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        User.objects.create_user("ivan", password="pass-12345")
        services.share_todo_list(todo, "bob")
        services.share_todo_list(todo, "ivan")
        self.assertEqual(selectors.get_todo_list_detail(self.olena, todo.pk), todo)
        response = self.client.get(reverse("hello_app:todo_detail", args=[todo.pk]))
        self.assertEqual(response.status_code, 200)

    def test_foreign_note_edit_is_404(self):
        note = services.create_note(user=self.bob, title="Чужа")
        self.assertIsNone(selectors.get_own_note(self.olena, note.pk))
        response = self.client.get(reverse("hello_app:note_edit", args=[note.pk]))
        self.assertEqual(response.status_code, 404)

    def test_guest_can_toggle_item_but_not_delete_it(self):
        todo = services.create_todo_list(user=self.bob, title="Покупки на дачу")
        item = services.add_todo_item(todo, text="Купити цвяхи")
        services.share_todo_list(todo, "olena")
        self.client.post(reverse("hello_app:todo_item_toggle", args=[item.pk]))
        item.refresh_from_db()
        self.assertTrue(item.is_done)
        response = self.client.post(reverse("hello_app:todo_item_delete", args=[item.pk]))
        self.assertEqual(response.status_code, 404)

    def test_bad_filter_in_address_is_ignored(self):
        response = self.client.get(reverse("hello_app:note_list") + "?tag=abc&notebook=999")
        self.assertEqual(response.status_code, 200)

    def test_views_never_query_the_database_directly(self):
        source = (pathlib.Path(__file__).parent / "views.py").read_text(encoding="utf-8")
        self.assertNotIn(".objects.", source)
        self.assertNotIn("get_object_or_404", source)
