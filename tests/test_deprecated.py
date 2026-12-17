import json
import re
import tempfile
from pathlib import Path

from openapi_ts_fetch import generate

SPEC = {
    "openapi": "3.0.3",
    "info": {"title": "deprecated", "version": "1.0.0"},
    "paths": {
        "/servers/{id}/strict": {
            "patch": {
                "operationId": "setStrict",
                "tags": ["servers"],
                "deprecated": True,
                "responses": {"204": {"description": "ok"}},
            }
        },
        "/providers": {
            "post": {
                "operationId": "createProvider",
                "tags": ["servers"],
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "title": "ProviderRequest",
                                "type": "object",
                                "properties": {
                                    "organizationIds": {"type": "array", "items": {"type": "string"}},
                                    "organizationId": {"type": "string", "deprecated": True},
                                },
                            }
                        }
                    }
                },
                "responses": {"204": {"description": "ok"}},
            }
        },
    },
}


def _generated(relative: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        spec = Path(tmp) / "spec.json"
        spec.write_text(json.dumps(SPEC), encoding="utf-8")
        out = Path(tmp) / "out"
        generate(str(spec), str(out))
        return (out / relative).read_text(encoding="utf-8")


def _doc_before(source: str, declaration: str) -> str:
    match = re.search(r"/\*\*((?:(?!\*/).)*)\*/\s*" + declaration, source, re.DOTALL)
    assert match, declaration
    return match.group(1)


def test_deprecated_operations_are_tagged():
    api = _generated("apis/ServersApi.ts")
    assert "@deprecated" in _doc_before(api, r"async setStrict\(")
    assert "@deprecated" in _doc_before(api, r"async setStrictRaw\(")
    assert "@deprecated" not in _doc_before(api, r"async createProvider\(")


def test_deprecated_properties_are_tagged():
    model = _generated("models/ProviderRequest.ts")
    assert "@deprecated" in _doc_before(model, r"organizationId\?:")
    assert "@deprecated" not in _doc_before(model, r"organizationIds\?:")
