"""Validate text, JSON and file input before it enters the queue."""
import json
import os
import stat

MAX_BYTES = 64 * 1024
MAX_DEPTH = 16
MAX_NODES = 5000


class InputError(ValueError):
    """Raised when input is rejected."""


def _check_size(text):
    try:
        size = len(text.encode("utf-8"))
    except UnicodeEncodeError:
        raise InputError("input is not valid UTF-8") from None
    if size > MAX_BYTES:
        raise InputError("input is too large")


def validate_text(text):
    _check_size(text)
    if not text.strip():
        raise InputError("input is empty")
    if "\x00" in text:
        raise InputError("input contains a NUL character")
    return text


def _unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InputError("JSON has a duplicate key")
    return result


def _bad_constant(name):
    raise InputError(f"JSON value {name} is not allowed")


def _finite_float(value):
    number = float(value)
    if number in (float("inf"), float("-inf")):
        raise InputError("JSON number is out of range")
    return number


def validate_json(text):
    """Return the JSON text in a stable form, or raise InputError."""
    validate_text(text)
    try:
        value = json.loads(
            text,
            object_pairs_hook=_unique_keys,
            parse_constant=_bad_constant,
            parse_float=_finite_float,
        )
    except InputError:
        raise
    except (ValueError, RecursionError) as error:
        raise InputError(f"invalid JSON: {error}") from None

    nodes = 0
    stack = [(value, 1)]
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > MAX_NODES:
            raise InputError("JSON has too many values")
        if depth > MAX_DEPTH:
            raise InputError("JSON is nested too deeply")
        if isinstance(item, dict):
            stack.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            stack.extend((child, depth + 1) for child in item)

    result = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    _check_size(result)
    return result


def read_input_file(path):
    """Read a .txt or .json file. Return (kind, content)."""
    suffix = os.path.splitext(path)[1].lower()
    if suffix not in (".txt", ".json"):
        raise InputError("only .txt and .json files are accepted")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                raise InputError("not a regular file")
            data = handle.read(MAX_BYTES + 1)
    except OSError as error:
        raise InputError(f"cannot read file: {error.strerror}") from None
    if len(data) > MAX_BYTES:
        raise InputError("file is too large")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("file is not valid UTF-8") from None
    if suffix == ".json":
        return "json", validate_json(text)
    return "text", validate_text(text)
