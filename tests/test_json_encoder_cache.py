"""Check that JsonFormatter uses the current options after formatting a record."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import partial
import gc
import json
import logging
import pickle
from unittest.mock import Mock, patch, PropertyMock
import weakref

import pytest

from pythonjsonlogger.json import JsonEncoder, JsonFormatter


@pytest.mark.parametrize("encoder", [None, JsonEncoder])
def test_replacing_equal_json_default_applies_redaction(encoder: type[JsonEncoder] | None) -> None:
    @dataclass
    class Policy:
        redact: bool = field(compare=False)

        def __call__(self, obj: object) -> str:
            return "[redacted]" if self.redact else str(obj)

    formatter = JsonFormatter(
        json_enable_cache=True, json_encoder=encoder, json_default=Policy(False)
    )
    record = logging.makeLogRecord({"msg": "login", "token": b"secret"})
    assert json.loads(formatter.format(record))["token"] == "b'secret'"

    formatter.json_default = Policy(True)
    assert json.loads(formatter.format(record))["token"] == "[redacted]"
    return


def test_replacing_json_default_does_not_call_equality() -> None:
    class Callback:
        def __call__(self, obj: object) -> str:
            return "[custom]"

        def __eq__(self, other: object) -> bool:
            raise TypeError("cannot compare")

    formatter = JsonFormatter(json_enable_cache=True, json_default=Callback())
    record = logging.makeLogRecord({"msg": "hello", "value": b"hello"})
    assert json.loads(formatter.format(record))["value"] == "[custom]"

    formatter.json_default = str
    assert json.loads(formatter.format(record))["value"] == "b'hello'"
    return


def test_replacing_expired_json_default_proxy() -> None:
    def callback(obj: object) -> str:
        return "[custom]"

    formatter = JsonFormatter(json_enable_cache=True, json_default=weakref.proxy(callback))
    record = logging.makeLogRecord({"msg": "hello", "value": b"hello"})
    assert json.loads(formatter.format(record))["value"] == "[custom]"

    del callback
    gc.collect()
    formatter.json_default = str
    assert json.loads(formatter.format(record))["value"] == "b'hello'"
    return


def test_replacing_equal_indent_uses_new_whitespace() -> None:
    class Indent(str):
        def __eq__(self, other: object) -> bool:
            return isinstance(other, str) and self.expandtabs() == other.expandtabs()

    formatter = JsonFormatter(json_enable_cache=True, json_indent=Indent("\t"))
    record = logging.makeLogRecord({"msg": "hello"})
    assert formatter.format(record) == '{\n\t"message": "hello"\n}'

    formatter.json_indent = " " * 8
    # A previous local indent class must not prevent pickling.
    pickle.dumps(formatter)
    assert formatter.format(record) == '{\n        "message": "hello"\n}'
    return


def test_pickle_after_replacing_ensure_ascii_proxy() -> None:
    formatter = JsonFormatter(json_enable_cache=True, json_ensure_ascii=Mock(spec=bool))
    record = logging.makeLogRecord({"msg": "é"})
    assert r"\u00e9" in formatter.format(record)

    formatter.json_ensure_ascii = False
    restored = pickle.loads(pickle.dumps(formatter))
    assert "é" in restored.format(record)
    return


def test_pickle_after_replacing_unpicklable_json_default() -> None:
    formatter = JsonFormatter(json_enable_cache=True, json_default=lambda obj: "[custom]")
    record = logging.makeLogRecord({"msg": "hello", "value": b"hello"})
    assert json.loads(formatter.format(record))["value"] == "[custom]"

    formatter.json_default = str
    restored = pickle.loads(pickle.dumps(formatter))
    assert json.loads(restored.format(record))["value"] == "b'hello'"
    return


def test_switching_to_custom_encoder_releases_old_json_default() -> None:
    class CustomEncoder(JsonEncoder):
        pass

    def callback(obj: object) -> str:
        return "[custom]"

    ref = weakref.ref(callback)
    formatter = JsonFormatter(json_enable_cache=True, json_default=callback)
    record = logging.makeLogRecord({"msg": "hello", "value": b"hello"})
    assert json.loads(formatter.format(record))["value"] == "[custom]"

    formatter.json_default = str
    formatter.json_encoder = CustomEncoder
    del callback
    assert json.loads(formatter.format(record))["value"] == "b'hello'"
    gc.collect()
    assert ref() is None
    return


@pytest.mark.parametrize(
    "environment, option, enabled",
    [
        (None, "omitted", False),
        ("1", "omitted", True),
        (None, None, False),
        ("0", None, False),
        ("1", None, True),
        ("1", False, False),
        ("0", True, True),
    ],
)
def test_cache_opt_in(
    monkeypatch: pytest.MonkeyPatch,
    environment: str | None,
    option: bool | str | None,
    enabled: bool,
) -> None:
    variable = "PYTHONJSONLOGGER_JSON_ENABLE_CACHE"
    if environment is None:
        monkeypatch.delenv(variable, raising=False)
    else:
        monkeypatch.setenv(variable, environment)

    formatter = (
        JsonFormatter() if isinstance(option, str) else JsonFormatter(json_enable_cache=option)
    )
    monkeypatch.delenv(variable, raising=False)
    record = logging.makeLogRecord({"msg": "hello"})
    formatter.format(record)
    encoder = formatter._cached_encoder
    assert (encoder is not None) is enabled
    formatter.format(record)
    assert formatter._cached_encoder is encoder
    return


def test_switching_to_custom_serializer_bypasses_cache() -> None:
    formatter = JsonFormatter(json_enable_cache=True)
    record = logging.makeLogRecord({"msg": "hello", "a": 1})
    assert formatter.format(record) == '{"message": "hello", "a": 1}'
    formatter.json_serializer = partial(json.dumps, sort_keys=True)
    assert formatter.format(record) == '{"a": 1, "message": "hello"}'
    return


def test_json_options_changed_after_first_record() -> None:
    formatter = JsonFormatter(json_enable_cache=True)
    record = logging.makeLogRecord({"msg": "é", "extra": b"hello"})
    assert r"\u00e9" in formatter.format(record)

    formatter.json_ensure_ascii = False
    assert "é" in formatter.format(record)

    formatter.json_indent = 2
    assert formatter.format(record).startswith('{\n  "message"')

    formatter.json_default = lambda obj: "[custom]"
    assert json.loads(formatter.format(record))["extra"] == "[custom]"
    return


def test_json_custom_encoder_created_for_each_record() -> None:
    class CountingEncoder(JsonEncoder):
        count = 0

        def default(self, o: object) -> int:
            self.count += 1
            return self.count

    formatter = JsonFormatter(json_enable_cache=True, json_encoder=CountingEncoder)
    record = logging.makeLogRecord({"msg": "hello", "extra": b"hello"})

    for _ in range(2):
        assert json.loads(formatter.format(record))["extra"] == 1
    return


@pytest.mark.parametrize("enabled", [False, True])
def test_dynamic_default_is_read_once(enabled: bool) -> None:
    class Formatter(JsonFormatter):
        pass

    formatter = Formatter(json_enable_cache=enabled)
    policy = PropertyMock(side_effect=[lambda obj: "[redacted]", None])
    with patch.object(Formatter, "json_default", policy, create=True):
        result = formatter.jsonify_log_record({"token": b"secret"})

    assert json.loads(result)["token"] == "[redacted]"
    policy.assert_called_once_with()
    return
