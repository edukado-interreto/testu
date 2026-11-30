from http import HTTPStatus

import pytest
from django.urls import reverse

from apps.exercises.models import CEFR, Exercise, ExerciseReaction

pytestmark = pytest.mark.django_db

LIST_URL = reverse("api:exercise-list")


def detail_url(exercise, action="detail"):
    return reverse(f"api:exercise-{action}", args=[exercise.lid])


def names(response):
    return {item["name"] for item in response.data["results"]}


class TestList:
    def test_anonymous_sees_searchable_only(self, client, exercise_factory):
        exercise_factory(name="Public")
        exercise_factory(name="Hidden", searchable=False)
        response = client.get(LIST_URL)
        assert response.status_code == HTTPStatus.OK
        assert names(response) == {"Public"}

    def test_author_also_sees_own_hidden(self, logged_client, exercise_factory):
        exercise_factory(name="Public")
        exercise_factory(name="Hidden", searchable=False)
        exercise_factory(name="Mine", searchable=False, created_by=logged_client.user)
        response = logged_client.get(LIST_URL)
        assert names(response) == {"Public", "Mine"}

    def test_data_not_in_list(self, client, exercise):
        item = client.get(LIST_URL).data["results"][0]
        assert "data" not in item
        assert item["lid"] == exercise.lid
        assert item["created_by"] == exercise.created_by.username
        assert item["url"] == f"/exercise/{exercise.lid}"
        assert item["likes"] == 0
        assert item["liked"] is None

    def test_ordered_by_likes(self, client, exercise_factory, user_factory):
        exercise_factory(name="Unloved")
        loved = exercise_factory(name="Loved")
        ExerciseReaction.objects.create(user=user_factory(), exercise=loved)
        results = client.get(LIST_URL).data["results"]
        assert [item["name"] for item in results] == ["Loved", "Unloved"]
        assert results[0]["likes"] == 1

    @pytest.mark.parametrize(
        ("params", "expected"),
        [
            ({"name": "verb"}, {"Verbs"}),
            ({"src_lang": "eo,fr"}, {"Verbs", "Nouns"}),
            ({"lang_learn_lang": "de"}, {"Nouns"}),
            ({"tags": "grammar"}, {"Verbs"}),
            ({"cefr_level_min": CEFR.B2}, {"Nouns"}),
            ({"cefr_level_max": CEFR.A2}, {"Verbs"}),
        ],
    )
    def test_filters(self, client, exercise_factory, params, expected):
        verbs = exercise_factory(
            name="Verbs",
            src_lang="eo",
            lang_learn_lang="en",
            lang_learn_cefr_level_min=CEFR.A1,
            lang_learn_cefr_level_max=CEFR.B1,
        )
        verbs.tags.add(verbs.tags.model.objects.get(name="grammar"))
        exercise_factory(
            name="Nouns",
            src_lang="fr",
            lang_learn_lang="de",
            lang_learn_cefr_level_min=CEFR.B1,
            lang_learn_cefr_level_max=CEFR.C1,
        )
        exercise_factory(name="Other", src_lang="pl", lang_learn_lang="pl")
        assert names(client.get(LIST_URL, params)) == expected

    def test_filter_by_author_username(self, client, exercise_factory, user):
        exercise_factory(name="Mine", created_by=user)
        exercise_factory(name="Other")
        response = client.get(LIST_URL, {"created_by": user.username})
        assert names(response) == {"Mine"}


class TestRetrieve:
    def test_retrieve(self, client, exercise):
        response = client.get(detail_url(exercise))
        assert response.status_code == HTTPStatus.OK
        assert response.data["data"] == exercise.data

    def test_lid_is_case_insensitive(self, client, exercise):
        response = client.get(
            reverse("api:exercise-detail", args=[exercise.lid.upper()])
        )
        assert response.status_code == HTTPStatus.OK

    def test_hidden_exercise_reachable_with_link(self, client, exercise_factory):
        exercise = exercise_factory(searchable=False)
        assert client.get(detail_url(exercise)).status_code == HTTPStatus.OK

    def test_liked(self, logged_client, exercise):
        ExerciseReaction.objects.create(user=logged_client.user, exercise=exercise)
        assert logged_client.get(detail_url(exercise)).data["liked"] == 1


class TestWrite:
    payload = {
        "name": "New",
        "description": "Desc.",
        "data": {"questions": []},
        "src_lang": "eo",
        "lang_learn_lang": "en",
        "tags": ["grammar", "music"],
    }

    def test_create_anonymous(self, client):
        response = client.post(LIST_URL, self.payload, format="json")
        assert response.status_code == HTTPStatus.UNAUTHORIZED

    def test_create(self, logged_client):
        response = logged_client.post(LIST_URL, self.payload, format="json")
        assert response.status_code == HTTPStatus.CREATED
        exercise = Exercise.objects.get(lid=response.data["lid"])
        assert exercise.created_by == logged_client.user
        assert exercise.data == self.payload["data"]
        assert set(exercise.tags.values_list("name", flat=True)) == {"grammar", "music"}

    def test_create_with_unknown_tag(self, logged_client):
        payload = {**self.payload, "tags": ["does-not-exist"]}
        response = logged_client.post(LIST_URL, payload, format="json")
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "tags" in response.data

    def test_update_own(self, logged_client, exercise_factory):
        exercise = exercise_factory(created_by=logged_client.user)
        response = logged_client.patch(detail_url(exercise), {"name": "Renamed"})
        assert response.status_code == HTTPStatus.OK
        exercise.refresh_from_db()
        assert exercise.name == "Renamed"

    def test_delete_own(self, logged_client, exercise_factory):
        exercise = exercise_factory(created_by=logged_client.user)
        response = logged_client.delete(detail_url(exercise))
        assert response.status_code == HTTPStatus.NO_CONTENT
        assert not Exercise.objects.filter(pk=exercise.pk).exists()

    @pytest.mark.xfail(
        reason="Any authenticated user can modify the exercises of others",
        strict=True,
    )
    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_cannot_modify_others(self, logged_client, exercise_factory, method):
        exercise = exercise_factory()  # created by another user
        response = getattr(logged_client, method)(detail_url(exercise), {"name": "X"})
        assert response.status_code == HTTPStatus.FORBIDDEN


class TestLike:
    def test_anonymous(self, client, exercise):
        response = client.post(detail_url(exercise, "like"))
        assert response.status_code == HTTPStatus.UNAUTHORIZED

    def test_like_then_unlike(self, logged_client, exercise):
        url = detail_url(exercise, "like")
        assert logged_client.post(url).data == {"liked": 1}
        assert exercise.exercisereaction_set.count() == 1
        assert logged_client.post(url).data == {"liked": None}
        assert exercise.exercisereaction_set.count() == 0
