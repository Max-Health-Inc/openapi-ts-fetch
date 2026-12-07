import json
import tempfile
from pathlib import Path

from openapi_ts_fetch import generate

PETSTORE_SPEC = Path(__file__).parent.parent / "examples" / "petstore.json"


def test_yaml_spec_generates_same_clients_as_json():
    yaml = __import__("yaml")
    spec = json.loads(PETSTORE_SPEC.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmpdir:
        yaml_path = Path(tmpdir) / "petstore.yaml"
        yaml_path.write_text(yaml.safe_dump(spec), encoding="utf-8")
        from_yaml = generate(str(yaml_path), str(Path(tmpdir) / "yaml"))
        from_json = generate(str(PETSTORE_SPEC), str(Path(tmpdir) / "json"))
    assert from_yaml == from_json
