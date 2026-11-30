from factory import SubFactory
from factory.django import DjangoModelFactory

from apps.core.factories import UserFactory
from apps.core.tests.utils import fake_attr

from .models import Exam, Exercise, Submission, Tag


class TagFactory(DjangoModelFactory):
    class Meta:
        model = Tag

    name = fake_attr("unique.word")


class ExerciseFactory(DjangoModelFactory):
    class Meta:
        model = Exercise

    name = fake_attr("sentence", nb_words=3)
    description = fake_attr("paragraph")
    created_by = SubFactory(UserFactory)
    data = fake_attr("pydict", nb_elements=3, value_types=[str])
    src_lang = "eo"
    lang_learn_lang = "en"


class ExamFactory(DjangoModelFactory):
    class Meta:
        model = Exam

    name = fake_attr("sentence", nb_words=3)
    description = fake_attr("paragraph")
    created_by = SubFactory(UserFactory)
    exercise = SubFactory(ExerciseFactory)


class SubmissionFactory(DjangoModelFactory):
    class Meta:
        model = Submission

    created_by = SubFactory(UserFactory)
    exam = SubFactory(ExamFactory)
    exercise = SubFactory(ExerciseFactory)
    data = fake_attr("pydict", nb_elements=3, value_types=[str])
    score = fake_attr("pyint", max_value=100)
