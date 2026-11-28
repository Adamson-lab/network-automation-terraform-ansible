import json
from pathlib import Path
import sys


def run_doctor(root: Path) -> int:
    failures: list[str] = []
    cfg_path = root / "config" / "network_automation_defaults.json"
    schema_path = root / "schema" / "network_intent.schema.json"
    intents_dir = root / "network-intents"

    if not cfg_path.exists():
        failures.append("x missing config/network_automation_defaults.json")
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if cfg.get("max_vlan_id") != 4094:
                failures.append("x max_vlan_id must equal 4094 in config/network_automation_defaults.json")
        except Exception as exc:
            failures.append(f"x invalid json in config/network_automation_defaults.json: {exc}")

    if not schema_path.exists():
        failures.append("x missing schema/network_intent.schema.json")
    else:
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"x invalid json in schema/network_intent.schema.json: {exc}")

    intents = sorted(intents_dir.glob("*.yaml")) if intents_dir.exists() else []
    if not intents:
        failures.append("x no YAML files found in network-intents/")

    if failures:
        for f in failures:
            print(f)
        return 1

    print(f"ok network automation config, schema, and {len(intents)} intent files verified")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    sys.exit(run_doctor(repo_root))
