from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError

from apps.exercises.models import (
    Exam,
    ExamReaction,
    Exercise,
    ExerciseReaction,
    Submission,
    Tag,
    UploadedFile,
)

pytestmark = pytest.mark.django_db


def test_tags_available_are_created_by_migration():
    assert Tag.objects.filter(name="grammar").exists()


@pytest.mark.parametrize("model", [Exercise, Exam])
class TestLid:
    def test_lid_generated(self, model, user):
        obj = model.objects.create(name="Name", created_by=user)
        assert len(obj.lid) == 7

    def test_lid_collision_generates_a_new_one(self, model, user):
        model.objects.create(name="First", lid="aaaaaaa")
        with patch("apps.exercises.models.long_id", return_value="bbbbbbb"):
            obj = model(name="Second", lid="aaaaaaa")
            obj.save()
        assert obj.lid == "bbbbbbb"

    def test_lid_kept_on_update(self, model, user):
        obj = model.objects.create(name="Name")
        lid = obj.lid
        obj.name = "Other"
        obj.save()
        obj.refresh_from_db()
        assert obj.lid == lid


def test_exercise_str_and_url(exercise):
    assert str(exercise) == exercise.name
    assert exercise.get_absolute_url() == f"/exercise/{exercise.lid}"


def test_exam_str_and_url(exam):
    assert str(exam) == exam.name
    assert exam.get_absolute_url() == f"/exam/{exam.lid}"


class TestSubmissionStr:
    def test_with_exam(self, submission):
        expected = f"{submission.created_by.get_username()} for {submission.exam.name}"
        assert str(submission) == expected

    def test_with_exercise_only(self, submission_factory):
        submission = submission_factory(exam=None)
        expected = (
            f"{submission.created_by.get_username()} for {submission.exercise.name}"
        )
        assert str(submission) == expected

    def test_guest_without_exam_or_exercise(self):
        submission = Submission.objects.create(guest="Zamenhof")
        assert str(submission) == "Zamenhof for NO EXAM OR EXERCISE"


class TestReactions:
    def test_exercise_reaction(self, user, exercise):
        reaction = ExerciseReaction.objects.create(user=user, exercise=exercise)
        assert reaction.weight == 1
        assert str(reaction) == f"{user} liked: {exercise}"
        with pytest.raises(IntegrityError):
            ExerciseReaction.objects.create(user=user, exercise=exercise)

    def test_exam_reaction(self, user, exam):
        reaction = ExamReaction.objects.create(user=user, exam=exam)
        assert str(reaction) == f"{user} liked: {exam}"
        with pytest.raises(IntegrityError):
            ExamReaction.objects.create(user=user, exam=exam)


def test_uploaded_file_deleted_with_instance():
    uploaded = UploadedFile.objects.create(
        file_name="a.png", file=SimpleUploadedFile("a.png", b"png")
    )
    assert str(uploaded) == "a.png"
    storage, name = uploaded.file.storage, uploaded.file.name
    assert storage.exists(name)
    uploaded.delete()
    assert not storage.exists(name)
