# Unit Test Suite

Covers `validate_intent`, `parse_intent_yaml`, `compile_intents`, `AutomationAuditChain`, and `run_doctor` in `tests/test_netauto.py`.

## Reference

- Intent manifests live in `network-intents/*.yaml` and follow `schema/network_intent.schema.json`.
- Defaults live in `config/network_automation_defaults.json`.
- Run `PYTHONPATH=src python3 -m netauto.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after changes.
