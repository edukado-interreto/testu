from http import HTTPStatus

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.exercises.models import Report, Tag, UploadedFile

pytestmark = pytest.mark.django_db


class TestAuthors:
    url = reverse("api:authors-list")

    def test_count_searchable_exercises(self, client, user_factory, exercise_factory):
        alice = user_factory(username="alice")
        bob = user_factory(username="bob")
        user_factory(username="nobody")
        exercise_factory.create_batch(2, created_by=alice)
        exercise_factory(created_by=bob)
        exercise_factory(created_by=bob, searchable=False)

        response = client.get(self.url)
        assert response.status_code == HTTPStatus.OK
        assert [(a["username"], a["count"]) for a in response.data["results"]] == [
            ("alice", 2),
            ("bob", 1),
        ]

    def test_read_only(self, logged_client):
        response = logged_client.post(self.url, {"username": "x"})
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED


class TestLanguages:
    def test_list(self, client):
        response = client.get(reverse("api:language-list"))
        assert response.data == {
            "learn": "http://testserver/api/v1/languages/learn/",
            "source": "http://testserver/api/v1/languages/source/",
        }

    @pytest.mark.parametrize(
        ("action", "expected"),
        [
            ("learn", [{"code": "en", "count": 2}, {"code": "de", "count": 1}]),
            ("source", [{"code": "eo", "count": 3}]),
        ],
    )
    def test_counts(self, client, exercise_factory, action, expected):
        exercise_factory.create_batch(2, src_lang="eo", lang_learn_lang="en")
        exercise_factory(src_lang="eo", lang_learn_lang="de")
        response = client.get(reverse(f"api:language-{action}"))
        assert response.status_code == HTTPStatus.OK
        assert response.data == expected


class TestTags:
    def test_list_all_tags(self, client):
        response = client.get(reverse("api:tag-list"), {"limit": 1000})
        assert response.data["count"] == Tag.objects.count()

    def test_used(self, client, exercise_factory):
        grammar = Tag.objects.get(name="grammar")
        music = Tag.objects.get(name="music")
        exercise_factory().tags.add(grammar, music)
        exercise_factory().tags.add(grammar)
        response = client.get(reverse("api:tag-used"))
        results = [(t["name"], t["count"]) for t in response.data["results"]]
        assert results == [("grammar", 2), ("music", 1)]


class TestReports:
    url = reverse("api:report-list")

    def test_anonymous(self, client, exercise):
        data = {"exercise": exercise.lid, "nature": "mistake"}
        assert client.post(self.url, data).status_code == HTTPStatus.UNAUTHORIZED

    def test_list_not_allowed(self, logged_client):
        assert logged_client.get(self.url).status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_mistake_mails_the_author(
        self, logged_client, exercise_factory, mailoutbox
    ):
        exercise = exercise_factory()  # created by another user
        data = {"exercise": exercise.lid, "nature": "mistake", "description": "Typo"}
        response = logged_client.post(self.url, data)
        assert response.status_code == HTTPStatus.CREATED
        report = Report.objects.get()
        assert report.user == logged_client.user

        author = exercise.created_by
        assert len(mailoutbox) == 1
        assert mailoutbox[0].to == [f"{author.username} <{author.email}>"]
        assert logged_client.user.username in mailoutbox[0].subject
        assert "Typo" in mailoutbox[0].body
        assert f"https://www.testu.eu/exercise/{exercise.lid}" in mailoutbox[0].body

    def test_misuse_mails_the_admins(self, logged_client, exercise_factory, mailoutbox):
        exercise = exercise_factory()  # created by another user
        data = {"exercise": exercise.lid, "nature": "misuse", "description": "Spam"}
        response = logged_client.post(self.url, data)
        assert response.status_code == HTTPStatus.CREATED
        assert len(mailoutbox) == 1
        assert mailoutbox[0].to == ["admin@testu.eu"]
        assert mailoutbox[0].subject.startswith("Misuse: ")
        assert "Spam" in mailoutbox[0].body


class TestUpload:
    url = "/api/v1/upload/"

    def upload(self, client, name="My Image.png", content_type="image/png", **data):
        file = SimpleUploadedFile(name, b"content", content_type=content_type)
        return client.post(self.url, {"file": file, **data})

    def test_upload_image(self, client):
        response = self.upload(client, type="image")
        assert response.status_code == HTTPStatus.OK
        data = response.json()
        assert data["name"] == "my-image.png"
        assert data["type"] == "image"
        assert data["url"] == "/assets/media/uploads/my-image.png"
        assert UploadedFile.objects.filter(pk=data["id"]).exists()

    def test_same_name_gets_a_suffix(self, client):
        self.upload(client, type="image")
        response = self.upload(client, type="image")
        assert response.json()["name"] == "my-image1.png"

    def test_upload_audio(self, client):
        response = self.upload(client, "a.ogg", "audio/ogg", type="audio")
        assert response.status_code == HTTPStatus.OK
        assert response.json()["type"] == "audio"

    @pytest.mark.parametrize(
        ("content_type", "type", "error"),
        [
            ("image/png", "video", "Unknown type"),
            ("audio/ogg", "image", "must be an image"),
            ("image/png", "audio", "must be an audio file"),
        ],
    )
    def test_invalid(self, client, content_type, type, error):
        response = self.upload(client, content_type=content_type, type=type)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert error in response.json()["error"]
        assert not UploadedFile.objects.exists()

    def test_missing_type(self, client):
        response = self.upload(client)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "Missing parameter: type"}

    def test_missing_file(self, client):
        response = client.post(self.url, {"type": "image"})
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json() == {"error": "Missing parameter: file"}

    def test_get(self, client):
        response = client.get(self.url)
        assert response.status_code == HTTPStatus.BAD_REQUEST
