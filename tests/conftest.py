
import pytest

from config.settings import settings


def pytest_collection_modifyitems(items):

    module = settings.module

    if module == "all":
        return

    selected = []
    deselected = []

    for item in items:

        if module in item.keywords:
            selected.append(item)
        else:
            deselected.append(item)

    items[:] = selected

    if deselected:
        config = item.config if items else None

        if config is not None:
            config.hook.pytest_deselected(items=deselected)
