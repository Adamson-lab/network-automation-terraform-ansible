# Apply Fabric Intent Playbook

Explains `ansible/playbooks/apply_fabric_intent.yml` and its `bgp_peering` and `vlan_segment` role sequence.

## Reference

- Intent manifests live in `network-intents/*.yaml` and follow `schema/network_intent.schema.json`.
- Defaults live in `config/network_automation_defaults.json`.
- Run `PYTHONPATH=src python3 -m netauto.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after changes.
