"""pytest plugin: run checks described by *.card.toml files and show where each expectation comes from."""
import importlib
import tomllib

import pytest

REQUIRED = ("claim", "source", "check")


def pytest_collect_file(file_path, parent):
    if file_path.name.endswith(".card.toml"):
        return CardFile.from_parent(parent, path=file_path)


class CardFile(pytest.File):
    def collect(self):
        card = tomllib.loads(self.path.read_text(encoding="utf-8"))
        yield CardItem.from_parent(self, name=self.path.name.removesuffix(".card.toml"), card=card)


class CardError(Exception):
    pass


class CardItem(pytest.Item):
    def __init__(self, *, card, **kwargs):
        super().__init__(**kwargs)
        self.card = card

    def runtest(self):
        missing = [key for key in REQUIRED if not str(self.card.get(key, "")).strip()]
        if missing:
            raise CardError(f"card has no {', '.join(missing)}")
        module, function = self.card["check"].split(":")
        problems = list(getattr(importlib.import_module(module), function)())
        if problems:
            shown = "\n".join(f"  - {problem}" for problem in problems[:5])
            raise CardError(f"{len(problems)} problem(s)\n{shown}")

    def repr_failure(self, excinfo):
        if isinstance(excinfo.value, CardError):
            return f"{excinfo.value}\nclaim:  {self.card.get('claim')}\nsource: {self.card.get('source')}"
        return super().repr_failure(excinfo)

    def reportinfo(self):
        return self.path, None, f"card: {self.name}"


def pytest_terminal_summary(terminalreporter):
    cards = getattr(terminalreporter.config, "_second_source_cards", [])
    unconfirmed = [item.name for item in cards if not item.card.get("confirmed_by")]
    if unconfirmed:
        terminalreporter.section("unconfirmed cards: no person has checked the source")
        for name in unconfirmed:
            terminalreporter.write_line(f"  {name}")


def pytest_collection_modifyitems(config, items):
    config._second_source_cards = [item for item in items if isinstance(item, CardItem)]
