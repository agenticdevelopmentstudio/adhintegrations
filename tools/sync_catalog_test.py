#!/usr/bin/env python3
"""Tests for sync_catalog.py — above all, that a bad catalog CAN fail.

A duplicated provider id or an authMethod outside the AuthMethod union must
stop the sync with a message naming the entry, never land in providers.json.

pytest-style functions with plain asserts.
Run: pytest tools/sync_catalog_test.py   or   python3 tools/sync_catalog_test.py"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "sync_catalog_under_test", Path(__file__).resolve().parent / "sync_catalog.py"
)
sync = importlib.util.module_from_spec(_SPEC)
sys.modules["sync_catalog_under_test"] = sync
_SPEC.loader.exec_module(sync)

TYPES_TS = """\
/** How a connection authenticates.
 *  - `oauth` standard OAuth 2 (the user's 'own' app).
 */
export type AuthMethod =
  | 'oauth'
  | 'oauth_instance'
  | 'plaid_link'
  | 'api_key'
  | 'app_password'
  | 'github_app';

export type SyncCursor = string;
"""

SIX = ["oauth", "oauth_instance", "plaid_link", "api_key", "app_password", "github_app"]


def catalog_ts(entries: str) -> str:
    return (
        "export interface ProviderCatalogEntry {\n"
        "  providerId: string;\n"
        "  authMethod: AuthMethod;\n"
        "}\n\n"
        "/** All providers. */\n"
        "export const PROVIDER_CATALOG: ProviderCatalogEntry[] = [\n"
        f"{entries}"
        "];\n\n"
        "export const PROVIDER_CATALOG_BY_ID: Record<string, ProviderCatalogEntry> = {};\n"
    )


TWO_ENTRIES = catalog_ts(
    """\
  {
    providerId: 'a',
    endUserConnectable: true,
    displayName: 'A',
    // the account's own login; not authMethod: 'api_key'
    authMethod: 'oauth',
    links: [{ label: 'A', url: 'https://a.example' }],
  },
  {
    providerId: 'b',
    displayName: 'B',
    configFields: [{ key: 'apiKey', label: 'Key', secret: true, required: true }],
    authMethod: 'api_key',
    description: 'B [beta] {x}.',
  },
"""
)


def expect_error(fn, *args) -> str:
    try:
        fn(*args)
    except sync.CatalogError as error:
        return str(error)
    raise AssertionError(f"{fn.__name__} did not raise CatalogError")


def make_backend(root: Path, catalog: str, types: str = TYPES_TS) -> Path:
    backend = root / "adhbackend"
    for rel, body in ((sync.CATALOG_REL, catalog), (sync.TYPES_REL, types)):
        path = backend / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return backend


def test_parses_ids_and_auth_methods_in_order():
    assert sync.parse_catalog(TWO_ENTRIES) == [
        {"id": "a", "authMethod": "oauth"},
        {"id": "b", "authMethod": "api_key"},
    ]


def test_parses_auth_method_union():
    assert sync.parse_auth_methods(TYPES_TS) == SIX


def test_duplicate_id_fails():
    duplicated = catalog_ts(
        "  { providerId: 'a', authMethod: 'oauth' },\n"
        "  { providerId: 'a', authMethod: 'api_key' },\n"
    )
    message = expect_error(sync.parse_catalog, duplicated)
    assert "duplicate" in message and "'a'" in message


def test_unknown_auth_method_fails():
    providers = sync.parse_catalog(catalog_ts("  { providerId: 'z', authMethod: 'magic' },\n"))
    message = expect_error(sync.validate, providers, SIX)
    assert "'z'" in message and "'magic'" in message


def test_unknown_auth_method_exits_2_naming_entry():
    with tempfile.TemporaryDirectory() as tmp:
        backend = make_backend(
            Path(tmp), catalog_ts("  { providerId: 'z', authMethod: 'magic' },\n")
        )
        repo = Path(tmp) / "repo"
        assert sync.main(["--backend", str(backend), "--repo", str(repo)]) == 2
        assert not (repo / sync.OUTPUT_REL).exists()


def test_entry_without_auth_method_fails():
    missing = catalog_ts(
        "  { providerId: 'a', authMethod: 'oauth' },\n"
        "  { providerId: 'b', displayName: 'B' },\n"
        "  { providerId: 'c', authMethod: 'oauth' },\n"
    )
    message = expect_error(sync.parse_catalog, missing)
    assert "'b'" in message and "authMethod" in message


def test_non_object_element_fails():
    for element in ("defineProvider({ providerId: 'b', authMethod: 'oauth' })", "...MORE"):
        src = catalog_ts("  { providerId: 'a', authMethod: 'oauth' },\n  " + element + ",\n")
        message = expect_error(sync.parse_catalog, src)
        assert "not an object literal" in message and element[:8] in message


def test_regex_literals_are_skipped():
    src = catalog_ts(
        "  {\n"
        "    providerId: 'a',\n"
        "    instanceUrlPattern: /^https:\\/\\/[^']+$/,\n"
        "    authMethod: 'oauth',\n"
        "  },\n"
        "  {\n"
        "    providerId: 'b',\n"
        "    pattern: /a\\/\\/b[/(]/gi.test(x) ? 1 : 2,\n"
        "    authMethod: 'api_key', // trailing 'comment\n"
        "  },\n"
    )
    assert sync.parse_catalog(src) == [
        {"id": "a", "authMethod": "oauth"},
        {"id": "b", "authMethod": "api_key"},
    ]


def test_division_is_not_a_regex():
    src = catalog_ts("  { providerId: 'a', ttl: 60 / 2, authMethod: 'oauth' }, // it's\n")
    assert sync.parse_catalog(src) == [{"id": "a", "authMethod": "oauth"}]


def test_empty_catalog_fails():
    assert "no entries" in expect_error(sync.parse_catalog, catalog_ts(""))


def test_missing_backend_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        assert sync.main(["--backend", str(Path(tmp) / "nope"), "--repo", tmp]) == 2


def _write_committed(repo: Path, body: str) -> None:
    output = repo / sync.OUTPUT_REL
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(body, encoding="utf-8")


def test_check_without_backend_validates_committed_and_exits_3():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        _write_committed(repo, sync.render([{"id": "a", "authMethod": "oauth"}], SIX))
        argv = ["--backend", str(Path(tmp) / "nope"), "--repo", str(repo), "--check"]
        assert sync.main(argv) == 3


def test_check_without_backend_rejects_malformed_committed():
    bad_bodies = (
        "{not json",
        '{"providers": []}\n',
        sync.render([{"id": "a", "authMethod": "magic"}], SIX),
    )
    for body in bad_bodies:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            _write_committed(repo, body)
            argv = ["--backend", str(Path(tmp) / "nope"), "--repo", str(repo), "--check"]
            assert sync.main(argv) == 2, body
    with tempfile.TemporaryDirectory() as tmp:
        argv = ["--backend", str(Path(tmp) / "nope"), "--repo", tmp, "--check"]
        assert sync.main(argv) == 2


def test_render_shape():
    text = sync.render([{"id": "a", "authMethod": "oauth"}], ["oauth"])
    assert text == (
        "{\n"
        '  "generatedBy": "tools/sync_catalog.py",\n'
        '  "source": "adhbackend/src/adh/src/integration/providers/catalog.ts",\n'
        '  "authMethods": ["oauth"],\n'
        '  "providers": [\n'
        '    { "id": "a", "authMethod": "oauth" }\n'
        "  ]\n"
        "}\n"
    )


def test_check_reports_stale():
    with tempfile.TemporaryDirectory() as tmp:
        backend = make_backend(Path(tmp), TWO_ENTRIES)
        repo = Path(tmp) / "repo"
        output = repo / sync.OUTPUT_REL
        output.parent.mkdir(parents=True)
        stale = '{"providers": []}\n'
        output.write_text(stale, encoding="utf-8")
        assert sync.main(["--backend", str(backend), "--repo", str(repo), "--check"]) == 1
        assert output.read_text(encoding="utf-8") == stale


def test_check_passes_when_current():
    with tempfile.TemporaryDirectory() as tmp:
        backend = make_backend(Path(tmp), TWO_ENTRIES)
        repo = Path(tmp) / "repo"
        assert sync.main(["--backend", str(backend), "--repo", str(repo)]) == 0
        written = (repo / sync.OUTPUT_REL).read_text(encoding="utf-8")
        assert '{ "id": "b", "authMethod": "api_key" }' in written
        assert sync.main(["--backend", str(backend), "--repo", str(repo), "--check"]) == 0


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
        except AssertionError as error:
            failed += 1
            print(f"FAIL {name}: {error}")
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
