from http import HTTPStatus

import pytest
from django.urls import reverse

from apps.exercises.models import Exam, Submission

pytestmark = pytest.mark.django_db

EXAMS_URL = reverse("api:exam-list")
SUBMISSIONS_URL = reverse("api:submission-list")


def exam_url(exam, action="detail"):
    return reverse(f"api:exam-{action}", args=[exam.lid])


class TestExams:
    def test_list(self, client, exam):
        response = client.get(EXAMS_URL)
        assert response.status_code == HTTPStatus.OK
        item = response.data["results"][0]
        assert item["lid"] == exam.lid
        assert item["exercise_lid"] == exam.exercise.lid
        assert item["created_by"] == exam.created_by.username
        assert item["url"] == f"/exam/{exam.lid}"
        assert item["likes"] == 0

    def test_filter_by_author_username(self, client, exam_factory, user):
        exam_factory(name="Mine", created_by=user)
        exam_factory(name="Other")
        response = client.get(EXAMS_URL, {"created_by": user.username})
        assert [item["name"] for item in response.data["results"]] == ["Mine"]

    def test_create_anonymous(self, client, exercise):
        data = {"name": "Exam", "exercise_lid": exercise.lid}
        assert client.post(EXAMS_URL, data).status_code == HTTPStatus.UNAUTHORIZED

    def test_create(self, logged_client, exercise):
        data = {"name": "Exam", "exercise_lid": exercise.lid, "accept_submission": True}
        response = logged_client.post(EXAMS_URL, data)
        assert response.status_code == HTTPStatus.CREATED
        exam = Exam.objects.get(lid=response.data["lid"])
        assert exam.created_by == logged_client.user
        assert exam.exercise == exercise
        assert exam.accept_submission

    def test_create_with_unknown_exercise(self, logged_client):
        data = {"name": "Exam", "exercise_lid": "unknown"}
        response = logged_client.post(EXAMS_URL, data)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "exercise_lid" in response.data

    @pytest.mark.xfail(
        reason="Any authenticated user can modify the exams of others", strict=True
    )
    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_cannot_modify_others(self, logged_client, exam_factory, method):
        exam = exam_factory()  # created by another user
        response = getattr(logged_client, method)(exam_url(exam), {"name": "X"})
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_like_then_unlike(self, logged_client, exam):
        url = exam_url(exam, "like")
        assert logged_client.post(url).data == {"liked": 1}
        assert logged_client.get(exam_url(exam)).data["liked"] == 1
        assert logged_client.post(url).data == {"liked": None}
        assert not exam.examreaction_set.exists()


class TestExamSubmissions:
    def test_anonymous(self, client, exam):
        response = client.get(exam_url(exam, "submissions"))
        assert response.status_code == HTTPStatus.UNAUTHORIZED

    def test_not_the_author(self, logged_client, exam_factory):
        exam = exam_factory()  # created by another user
        response = logged_client.get(exam_url(exam, "submissions"))
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_author(self, client, submission_factory, exam):
        submission_factory(exam=exam)
        submission_factory()  # Other exam
        client.force_authenticate(exam.created_by)
        response = client.get(exam_url(exam, "submissions"))
        assert response.status_code == HTTPStatus.OK
        assert len(response.data) == 1
        assert response.data[0]["exam_lid"] == exam.lid


class TestSubmissions:
    def test_list_anonymous(self, client):
        assert client.get(SUBMISSIONS_URL).status_code == HTTPStatus.UNAUTHORIZED

    def test_list_own_only(self, logged_client, submission_factory):
        own = submission_factory(created_by=logged_client.user)
        submission_factory()
        response = logged_client.get(SUBMISSIONS_URL)
        assert [item["pk"] for item in response.data["results"]] == [own.pk]

    def test_create_as_guest(self, client, exam):
        data = {
            "guest": "Zamenhof",
            "exam_lid": exam.lid,
            "exercise_lid": exam.exercise.lid,
            "exercise": {"answers": [1, 2]},
            "score": 80,
        }
        response = client.post(SUBMISSIONS_URL, data, format="json")
        assert response.status_code == HTTPStatus.CREATED
        submission = Submission.objects.get()
        assert submission.created_by is None
        assert submission.guest == "Zamenhof"
        assert submission.exam == exam
        assert submission.data == {"answers": [1, 2]}

    def test_create_anonymous_without_guest(self, client, exam):
        data = {"exam_lid": exam.lid, "exercise_lid": None, "exercise": {}}
        response = client.post(SUBMISSIONS_URL, data, format="json")
        assert response.status_code == HTTPStatus.UNAUTHORIZED

    def test_create_as_user(self, logged_client, exercise):
        data = {"exam_lid": None, "exercise_lid": exercise.lid, "exercise": {}}
        response = logged_client.post(SUBMISSIONS_URL, data, format="json")
        assert response.status_code == HTTPStatus.CREATED
        assert response.data["created_by"] == logged_client.user.username
        assert Submission.objects.get().created_by == logged_client.user
