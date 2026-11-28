import argparse
import json
from pathlib import Path
import sys
from typing import Any

from ledger.automation_chain import AutomationAuditChain

ALLOWED_TOPOLOGIES = {"leaf-spine", "transit-peering", "campus-fabric"}
ALLOWED_ENVIRONMENTS = {"staging", "production"}
REQUIRED_KEYS = {
    "intent_id",
    "site_code",
    "topology",
    "vlan_id",
    "local_asn",
    "environment",
    "owner_team",
}


def parse_intent_yaml(text: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if val.lower() == "true":
            parsed[key] = True
        elif val.lower() == "false":
            parsed[key] = False
        else:
            try:
                parsed[key] = int(val)
            except ValueError:
                parsed[key] = val
    return parsed


def validate_intent(intent: dict[str, Any]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    missing = sorted(REQUIRED_KEYS - set(intent.keys()))
    if missing:
        errors.append(f"missing required keys: {', '.join(missing)}")
        return False, errors

    extra = sorted(set(intent.keys()) - REQUIRED_KEYS)
    if extra:
        errors.append(f"unexpected keys: {', '.join(extra)}")

    if len(str(intent["intent_id"])) < 3:
        errors.append("intent_id must be at least 3 characters")

    if len(str(intent["site_code"])) < 2:
        errors.append("site_code must be at least 2 characters")

    topo = str(intent["topology"])
    if topo not in ALLOWED_TOPOLOGIES:
        errors.append(f"unsupported topology: {topo}")

    env = str(intent["environment"])
    if env not in ALLOWED_ENVIRONMENTS:
        errors.append(f"unsupported environment: {env}")

    # Enforce 802.1Q usable VLAN range 2..4094.
    vlan = intent["vlan_id"]
    if type(vlan) is not int or vlan < 2 or vlan > 4094:
        errors.append("vlan_id must be an integer between 2 and 4094")

    # Enforce 16-bit private ASN range 64512..65534.
    asn = intent["local_asn"]
    if type(asn) is not int or asn < 64512 or asn > 65534:
        errors.append("local_asn must be an integer between 64512 and 65534")

    return (len(errors) == 0), errors


def load_intents(intents_dir: Path) -> list[tuple[str, dict[str, Any]]]:
    items: list[tuple[str, dict[str, Any]]] = []
    for p in sorted(intents_dir.glob("*.yaml")):
        items.append((p.stem, parse_intent_yaml(p.read_text(encoding="utf-8"))))
    return items


def compile_intents(root: Path) -> dict[str, Any]:
    intents_dir = root / "network-intents"
    tf_gen = root / "generated" / "terraform-tfvars"
    ans_gen = root / "generated" / "ansible-vars"
    tf_gen.mkdir(parents=True, exist_ok=True)
    ans_gen.mkdir(parents=True, exist_ok=True)

    chain = AutomationAuditChain()
    compiled: list[dict[str, Any]] = []

    for name, intent in load_intents(intents_dir):
        ok, errs = validate_intent(intent)
        if not ok:
            raise ValueError(f"intent {name} invalid: {'; '.join(errs)}")
        payload = {
            "intent_id": intent["intent_id"],
            "site_code": intent["site_code"],
            "topology": intent["topology"],
            "vlan_id": intent["vlan_id"],
            "local_asn": intent["local_asn"],
            "environment": intent["environment"],
            "owner_team": intent["owner_team"],
        }
        tf_file = tf_gen / f"{name}.tfvars.json"
        ans_file = ans_gen / f"{name}.json"
        tf_file.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        ans_file.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        rec = chain.append("compiled_network_intent", payload)
        compiled.append({
            "name": name,
            "tfvars": str(tf_file.relative_to(root)),
            "ansible_vars": str(ans_file.relative_to(root)),
            "hash": rec.record_hash,
        })

    chain_ok, _ = chain.verify()
    return {
        "compiled_count": len(compiled),
        "chain_valid": chain_ok,
        "intents": compiled,
    }


def run_validate(root: Path) -> int:
    items = load_intents(root / "network-intents")
    if not items:
        print("x no intent YAML files found in network-intents/")
        return 1
    failed = 0
    for name, intent in items:
        ok, errs = validate_intent(intent)
        if ok:
            print(f"ok {name}: {intent['intent_id']} ({intent['topology']}, vlan={intent['vlan_id']}, asn={intent['local_asn']})")
        else:
            failed += 1
            print(f"x {name}: {'; '.join(errs)}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="netauto")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("compile")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[2]
    if args.cmd == "validate":
        return run_validate(root)
    if args.cmd == "compile":
        try:
            summary = compile_intents(root)
        except ValueError as exc:
            print(f"x {exc}")
            return 1
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
