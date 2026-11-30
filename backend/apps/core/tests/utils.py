from typing import Any

import factory
from faker import Faker

fake = Faker()


# https://faker.readthedocs.io/en/master/providers.html
def fake_attr(attr: str = "", func=None, **kwargs):
    """LazyAttribute calling a Faker provider, e.g. fake_attr("unique.email")."""

    def get_provider():
        if func:
            return func
        provider: Any = fake
        for name in attr.split("."):
            provider = getattr(provider, name)
        return provider

    return factory.LazyAttribute(lambda o: get_provider()(**kwargs))
