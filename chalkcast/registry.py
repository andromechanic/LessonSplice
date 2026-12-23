"""Command declarations and typed argument binding."""

from dataclasses import dataclass
from difflib import get_close_matches
import math
import re
from typing import Callable

from .model import Visual

ID = re.compile(r"[A-Za-z_][A-Za-z_0-9-]*\Z")
SLOTS = ("left", "right", "top", "center")
MISSING = object()
COMMANDS = {}


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("use an ID made of letters, digits, underscores or hyphens")
    return value


def number(value):
    result = float(value)
    if not math.isfinite(result) or abs(result) > 1e12:
        raise ValueError("use a finite number between -10^12 and 10^12")
    return result


def positive(value):
    result = number(value)
    if result <= 0:
        raise ValueError("use a positive number")
    return result


def count(value):
    result = number(value)
    if result != int(result) or not 1 <= result <= 100:
        raise ValueError("use a whole number from 1 to 100")
    return int(result)


def boolean(value):
    if str(value).lower() in ("true", "yes", "on"):
        return True
    if str(value).lower() in ("false", "no", "off"):
        return False
    raise ValueError("use true or false")


def interval(value):
    parts = value.split("..") if isinstance(value, str) else value
    try:
        a, b = map(number, parts)
    except ValueError:
        raise ValueError("use an interval such as -1..7") from None
    if a >= b:
        raise ValueError("the interval maximum must exceed its minimum")
    return a, b


def nums(value):
    parts = value.split(",") if isinstance(value, str) else value
    if not 1 <= len(parts) <= 32:
        raise ValueError("use 1 to 32 comma-separated numbers")
    try:
        return tuple(map(number, parts))
    except (ValueError, TypeError):
        raise ValueError("use comma-separated finite numbers, for example 0.5,1,2") from None


def rows(value):
    parsed = tuple(map(nums, value.split(";") if isinstance(value, str) else value))
    if not 1 <= len(parsed) <= 12 or len({len(row) for row in parsed}) != 1:
        raise ValueError("use 1 to 12 equal-length rows separated by semicolons")
    return parsed


def choice(*values):
    def convert(value):
        if value not in values:
            raise ValueError(f"choose {' or '.join(values)}")
        return value
    convert.choices = values
    return convert


def wording(value):
    result = str(value)
    if not result.strip() or len(result) > 4000:
        raise ValueError("provide 1 to 4000 characters of text")
    return result


@dataclass(frozen=True)
class Parameter:
    name: str
    parse: Callable = wording
    default: object = MISSING
    ref: str = ""


@dataclass(frozen=True)
class Command:
    name: str
    category: str
    description: str
    example: str
    params: tuple[Parameter, ...]
    handler: Callable
    creates: bool = True
    priority: bool = True

    @property
    def signature(self):
        terms = []
        for parameter in self.params:
            if parameter.default is MISSING:
                terms.append(parameter.name)
            else:
                value = parameter.default
                if isinstance(value, tuple):
                    value = "..".join(map(str, value))
                display = '""' if value == "" else str(value)
                terms.append(f"[{parameter.name}={display}]")
        return " ".join((self.name, *terms))

    def bind(self, positional, keywords):
        if len(positional) > len(self.params):
            raise ValueError(f"too many positional arguments. Use {self.signature}")
        values = dict(keywords)
        for parameter, value in zip(self.params, positional):
            if parameter.name in values:
                raise ValueError(f"'{parameter.name}' is supplied twice")
            values[parameter.name] = value
        unknown = values.keys() - {p.name for p in self.params}
        if unknown:
            bad = sorted(unknown)[0]
            fix = suggestion(bad, [p.name for p in self.params])
            raise ValueError(f"unknown parameter '{bad}'.{fix}")
        result = {}
        for parameter in self.params:
            value = values.get(parameter.name, MISSING)
            if value is MISSING:
                if parameter.default is MISSING:
                    raise ValueError(f"missing '{parameter.name}'. Use {self.signature}")
                result[parameter.name] = parameter.default
                continue
            try:
                result[parameter.name] = parameter.parse(value)
            except (ValueError, TypeError, OverflowError) as error:
                raise ValueError(f"{parameter.name}: {error}") from None
        return result


def suggestion(word, choices):
    matches = get_close_matches(word, choices, n=1)
    return f" Did you mean '{matches[0]}'?" if matches else ""


def add(name, category, description, example, *parameters, handler=None, creates=True, priority=True):
    if name in COMMANDS:
        raise ValueError(f"duplicate command declaration: {name}")

    def literal(args, objects):
        return Visual(name, args)

    COMMANDS[name] = Command(name, category, description, example, parameters,
                             handler or literal, creates, priority)


def reference(name="target", kind="*"):
    return Parameter(name, identifier, ref=kind)


def command(name):
    if name not in COMMANDS:
        raise ValueError(f"unknown command '{name}'.{suggestion(name, COMMANDS)}")
    return COMMANDS[name]
