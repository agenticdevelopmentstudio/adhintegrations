#!/usr/bin/env python3
"""Sync catalog/providers.json from adhbackend's provider catalog.

adhbackend's `src/adh/src/integration/providers/catalog.ts` (PROVIDER_CATALOG) is
the source of truth for which providers exist and how each one authenticates;
`src/adh/src/integration/types.ts` (the AuthMethod union) is the source of truth
for the auth methods. This script reads both, checks them, and writes the
provider ids and auth methods to catalog/providers.json, which both the Swift
and TypeScript tests read.

Usage:
    python3 tools/sync_catalog.py [--backend PATH] [--check] [--repo PATH]

--backend  adhbackend checkout; defaults to $ADHBACKEND_ROOT, else
           ~/Development/projects/services/adhbackend.
--check    write nothing; exit 1 when catalog/providers.json is stale. Without
           adhbackend it only validates the committed file and exits 3.
--repo     the adhintegrations checkout to write into; defaults to the one
           holding this script (a seam for tests).

Exit codes: 0 ok, 1 stale (--check only), 2 the input is missing or invalid,
3 skipped (--check only: adhbackend not found, so the committed
catalog/providers.json was validated for shape but not compared for freshness).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

CATALOG_REL = "src/adh/src/integration/providers/catalog.ts"
TYPES_REL = "src/adh/src/integration/types.ts"
OUTPUT_REL = "catalog/providers.json"
DEFAULT_BACKEND = "~/Development/projects/services/adhbackend"
STALE_MESSAGE = "catalog/providers.json is stale; run tools/sync_catalog.py"

_OPENERS = {"[": "]", "{": "}", "(": ")"}
_CLOSERS = {v: k for k, v in _OPENERS.items()}


class CatalogError(Exception):
    """The backend sources are missing or do not describe a valid catalog."""


_REGEX_KEYWORDS = {
    "return", "typeof", "case", "in", "of", "delete", "void", "throw", "new", "else", "do",
    "instanceof", "yield", "await",
}


def _regex_starts_at(src: str, i: int) -> bool:
    """True when the `/` at `i` opens a regex literal rather than dividing.

    A regex can only start where an expression can: at the start, after an
    operator or opening bracket, or after a keyword such as `return`."""
    if src.startswith(("//", "/*"), i):
        return False
    j = i - 1
    while j >= 0 and src[j].isspace():
        j -= 1
    if j < 0:
        return True
    if src[j] in "(,=:[!&|?{};+-*%<>~^":
        return True
    if src[j].isalnum() or src[j] in "_$":
        k = j
        while k >= 0 and (src[k].isalnum() or src[k] in "_$"):
            k -= 1
        return src[k + 1 : j + 1] in _REGEX_KEYWORDS
    return False


def _skip_regex(src: str, start: int) -> int:
    """Index just past the regex literal (and its flags) opening at `start`."""
    i = start + 1
    in_class = False
    while i < len(src):
        c = src[i]
        if c == "\n":
            break
        if c == "\\":
            i += 2
            continue
        if c == "[":
            in_class = True
        elif c == "]":
            in_class = False
        elif c == "/" and not in_class:
            i += 1
            while i < len(src) and src[i].isalpha():
                i += 1
            return i
        i += 1
    raise CatalogError(f"unterminated regex literal at offset {start}")


def _strip_comments(src: str) -> str:
    """Blank out // and /* */ comments, keeping string literals intact.

    Comments in catalog.ts hold apostrophes ("the account's media") and could
    hold `authMethod: '...'` examples, so they must be gone before any scan."""
    out: list[str] = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c in "'\"`":
            j = _skip_string(src, i)
            out.append(src[i:j])
            i = j
        elif c == "/" and _regex_starts_at(src, i):
            j = _skip_regex(src, i)
            out.append(src[i:j])
            i = j
        elif src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j == -1 else j
            out.append(" " * (j - i))
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j == -1 else j + 2
            out.append(re.sub(r"[^\n]", " ", src[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _skip_string(src: str, start: int) -> int:
    """Index just past the string literal opening at `start`."""
    quote = src[start]
    i = start + 1
    while i < len(src):
        if src[i] == "\\":
            i += 2
            continue
        if src[i] == quote:
            return i + 1
        i += 1
    raise CatalogError(f"unterminated string literal at offset {start}")


def _matching_close(src: str, open_index: int) -> int:
    """Index of the bracket closing the one at `open_index` (comments already stripped)."""
    stack = [src[open_index]]
    i = open_index + 1
    while i < len(src):
        c = src[i]
        if c in "'\"`":
            i = _skip_string(src, i)
            continue
        if c == "/" and _regex_starts_at(src, i):
            i = _skip_regex(src, i)
            continue
        if c in _OPENERS:
            stack.append(c)
        elif c in _CLOSERS:
            if stack[-1] != _CLOSERS[c]:
                raise CatalogError(f"mismatched {c!r} at offset {i}")
            stack.pop()
            if not stack:
                return i
        i += 1
    raise CatalogError(f"unclosed {src[open_index]!r} at offset {open_index}")


def _top_level_objects(body: str) -> list[str]:
    """The text of each element of an array body; every element must be a bare `{ ... }`.

    Raises CatalogError naming the start of any other element (a call, a spread,
    an identifier), since its fields cannot be read and would be silently lost."""
    objects: list[str] = []
    i, n = 0, len(body)
    while i < n:
        c = body[i]
        if c.isspace() or c == ",":
            i += 1
            continue
        if c != "{":
            snippet = body[i : i + 40].split("\n")[0].strip()
            raise CatalogError(
                f"PROVIDER_CATALOG element at offset {i} is not an object literal: {snippet!r}"
            )
        end = _matching_close(body, i)
        objects.append(body[i : end + 1])
        i = end + 1
        rest = body[i:].lstrip()
        if rest and rest[0] != ",":
            raise CatalogError(
                f"PROVIDER_CATALOG element ending at offset {i} is not an object literal "
                f"(followed by {rest[:20]!r})"
            )
    return objects


_STRING_VALUE = r"""\s*:\s*(?:'([^'\\]*)'|"([^"\\]*)")"""


def _field(entry: str, name: str) -> list[str]:
    return [a or b for a, b in re.findall(r"\b" + name + _STRING_VALUE, entry)]


def parse_catalog(catalog_ts: str) -> list[dict]:
    """[{"id", "authMethod"}, ...] for PROVIDER_CATALOG's entries, in catalog order.

    Raises CatalogError naming the entry for an entry without a providerId or an
    authMethod, a duplicated id, or no entries at all. Membership of each
    authMethod in the union is checked by `validate`."""
    src = _strip_comments(catalog_ts)
    head = re.search(r"\bPROVIDER_CATALOG\b[^=;]*=\s*\[", src)
    if head is None:
        raise CatalogError("PROVIDER_CATALOG array not found in catalog.ts")
    open_index = head.end() - 1
    body = src[open_index + 1 : _matching_close(src, open_index)]

    providers: list[dict] = []
    seen: set[str] = set()
    for position, entry in enumerate(_top_level_objects(body), start=1):
        ids = _field(entry, "providerId")
        if len(ids) != 1:
            raise CatalogError(
                f"PROVIDER_CATALOG entry #{position} has {len(ids)} providerId fields, expected 1"
            )
        provider_id = ids[0]
        if provider_id in seen:
            raise CatalogError(f"duplicate providerId '{provider_id}' (entry #{position})")
        seen.add(provider_id)
        methods = _field(entry, "authMethod")
        if not methods:
            raise CatalogError(f"provider '{provider_id}' has no authMethod")
        if len(methods) > 1:
            raise CatalogError(f"provider '{provider_id}' has {len(methods)} authMethod fields")
        providers.append({"id": provider_id, "authMethod": methods[0]})
    if not providers:
        raise CatalogError("PROVIDER_CATALOG has no entries")
    return providers


def parse_auth_methods(types_ts: str) -> list[str]:
    """The members of the `AuthMethod` string-literal union, in declaration order."""
    src = _strip_comments(types_ts)
    match = re.search(r"\btype\s+AuthMethod\s*=([^;]*);", src)
    if match is None:
        raise CatalogError("AuthMethod union not found in types.ts")
    members = [a or b for a, b in re.findall(r"""'([^'\\]*)'|"([^"\\]*)\"""", match.group(1))]
    if not members:
        raise CatalogError("AuthMethod union has no string-literal members")
    return members


def validate(providers: list[dict], auth_methods: list[str]) -> None:
    """Raise CatalogError naming the first provider whose authMethod is outside the union."""
    allowed = set(auth_methods)
    for provider in providers:
        if provider["authMethod"] not in allowed:
            raise CatalogError(
                f"provider '{provider['id']}' has authMethod '{provider['authMethod']}', "
                f"not in the AuthMethod union {auth_methods}"
            )


def render(providers: list[dict], auth_methods: list[str]) -> str:
    """providers.json text: 2-space indent, one provider per line, trailing newline."""
    lines = [
        "{",
        f'  "generatedBy": {json.dumps("tools/sync_catalog.py")},',
        f'  "source": {json.dumps("adhbackend/" + CATALOG_REL)},',
        f'  "authMethods": [{", ".join(json.dumps(m) for m in auth_methods)}],',
        '  "providers": [',
    ]
    rows = [
        f'    {{ "id": {json.dumps(p["id"])}, "authMethod": {json.dumps(p["authMethod"])} }}'
        for p in providers
    ]
    lines.append(",\n".join(rows))
    lines += ["  ]", "}"]
    return "\n".join(lines) + "\n"


def _default_backend() -> Path:
    return Path(os.environ.get("ADHBACKEND_ROOT") or DEFAULT_BACKEND).expanduser()


def _read(path: Path) -> str:
    if not path.is_file():
        raise CatalogError(f"missing {path}")
    return path.read_text(encoding="utf-8")


def validate_committed(text: str) -> list[dict]:
    """Providers of a committed providers.json, after checking its shape.

    Raises CatalogError for malformed JSON, a missing key, an empty provider
    list, or an authMethod outside the file's own authMethods."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise CatalogError(f"{OUTPUT_REL} is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise CatalogError(f"{OUTPUT_REL} is not a JSON object")
    for key in ("generatedBy", "source", "authMethods", "providers"):
        if key not in data:
            raise CatalogError(f"{OUTPUT_REL} has no '{key}' key")
    methods, providers = data["authMethods"], data["providers"]
    if not isinstance(methods, list) or not all(isinstance(m, str) for m in methods):
        raise CatalogError(f"{OUTPUT_REL} 'authMethods' is not a list of strings")
    if not isinstance(providers, list) or not providers:
        raise CatalogError(f"{OUTPUT_REL} has no providers")
    for provider in providers:
        if (
            not isinstance(provider, dict)
            or not isinstance(provider.get("id"), str)
            or not isinstance(provider.get("authMethod"), str)
        ):
            raise CatalogError(f"{OUTPUT_REL} has a provider without a string id and authMethod")
    validate(providers, methods)
    return providers


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--backend", type=Path, default=None, help="adhbackend checkout")
    parser.add_argument("--check", action="store_true", help="exit 1 if providers.json is stale")
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="adhintegrations checkout (default: the one holding this script)",
    )
    args = parser.parse_args(argv)
    backend = (args.backend or _default_backend()).expanduser()

    if args.check and not backend.is_dir():
        try:
            output = args.repo / OUTPUT_REL
            providers = validate_committed(_read(output))
        except CatalogError as error:
            print(f"sync_catalog: {error}", file=sys.stderr)
            return 2
        print(
            f"sync_catalog: adhbackend not found at {backend}; "
            "committed catalog is well formed, freshness not checked",
            file=sys.stderr,
        )
        return 3

    try:
        if not backend.is_dir():
            raise CatalogError(f"adhbackend not found at {backend}")
        auth_methods = parse_auth_methods(_read(backend / TYPES_REL))
        providers = parse_catalog(_read(backend / CATALOG_REL))
        validate(providers, auth_methods)
    except CatalogError as error:
        print(f"sync_catalog: {error}", file=sys.stderr)
        return 2

    text = render(providers, auth_methods)
    output = args.repo / OUTPUT_REL
    if args.check:
        current = output.read_text(encoding="utf-8") if output.is_file() else None
        if current != text:
            print(STALE_MESSAGE, file=sys.stderr)
            return 1
        print(f"{OUTPUT_REL} is current ({len(providers)} providers)")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    print(f"wrote {OUTPUT_REL} ({len(providers)} providers)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
