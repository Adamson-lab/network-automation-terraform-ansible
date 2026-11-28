from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ledger.automation_chain import AutomationAuditChain
from netauto.cli import compile_intents, parse_intent_yaml, run_validate, validate_intent
from scripts.doctor import run_doctor


class TestNetworkAutomationTerraformAnsible(unittest.TestCase):
    def test_validate_and_reject_invalid_intents(self) -> None:
        ok, errs = validate_intent({
            "intent_id": "net-lagos-ls-100",
            "site_code": "los01",
            "topology": "leaf-spine",
            "vlan_id": 100,
            "local_asn": 65100,
            "environment": "production",
            "owner_team": "net-automation-lagos",
        })
        self.assertTrue(ok, errs)

        bad_ok, bad_errs = validate_intent({
            "intent_id": "n1",
            "site_code": "x",
            "topology": "ring-mesh",
            "vlan_id": 5000,
            "local_asn": 100,
            "environment": "dev",
            "owner_team": "n",
        })
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_errs), 4)

    def test_compile_and_automation_chain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "network-intents").mkdir()
            (root / "network-intents" / "sample.yaml").write_text(
                "intent_id: net-sample-01\n"
                "site_code: los02\n"
                "topology: transit-peering\n"
                "vlan_id: 150\n"
                "local_asn: 65150\n"
                "environment: staging\n"
                "owner_team: net-stg\n",
                encoding="utf-8",
            )
            summary = compile_intents(root)
            self.assertEqual(summary["compiled_count"], 1)
            self.assertTrue(summary["chain_valid"])
            self.assertTrue((root / summary["intents"][0]["tfvars"]).exists())
            self.assertTrue((root / summary["intents"][0]["ansible_vars"]).exists())

    def test_doctor_and_validate_on_repo(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(run_doctor(root), 0)
        self.assertEqual(run_validate(root), 0)

    def test_yaml_parser_and_chain_tamper_detection(self) -> None:
        parsed = parse_intent_yaml("enabled: true\nvlan_id: 100\nsite_code: los01\n")
        self.assertEqual(parsed, {"enabled": True, "vlan_id": 100, "site_code": "los01"})

        chain = AutomationAuditChain()
        chain.append("init", {"intent": "i1"})
        chain.append("update", {"intent": "i2"})
        self.assertTrue(chain.verify()[0])

        # Mutate first record hash to verify chain tamper detection.
        chain._records[0] = chain._records[0].__class__(
            seq=1,
            prev_hash="0" * 64,
            action="init",
            payload_json='{"intent":"i1"}',
            record_hash="b" * 64,
        )
        ok, _ = chain.verify()
        self.assertFalse(ok)

    def test_bench_intent_validation(self) -> None:
        sample = {
            "intent_id": "net-lagos-ls-100",
            "site_code": "los01",
            "topology": "leaf-spine",
            "vlan_id": 100,
            "local_asn": 65100,
            "environment": "production",
            "owner_team": "net-automation-lagos",
        }
        iters = 2000
        t0 = time.perf_counter()
        for _ in range(iters):
            ok, _ = validate_intent(sample)
            self.assertTrue(ok)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        print(f"BENCH validate_intent ({iters} ops): {elapsed_ms:.2f} ms ({(elapsed_ms / iters) * 1000:.2f} us/op)")


if __name__ == "__main__":
    unittest.main()
