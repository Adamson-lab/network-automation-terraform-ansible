# Fabric Leaf-Spine Module

Documents `intent_id`, `site_code`, and `vlan_id` variables and outputs in `infra/modules/fabric-leaf-spine`.

## Reference

- Intent manifests live in `network-intents/*.yaml` and follow `schema/network_intent.schema.json`.
- Defaults live in `config/network_automation_defaults.json`.
- Run `PYTHONPATH=src python3 -m netauto.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after changes.
