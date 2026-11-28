# VLAN and ASN Allocation Rules

Covers 802.1Q VLAN range (`2..4094`) and private BGP ASN range (`64512..65534`) enforcement.

## Reference

- Intent manifests live in `network-intents/*.yaml` and follow `schema/network_intent.schema.json`.
- Defaults live in `config/network_automation_defaults.json`.
- Run `PYTHONPATH=src python3 -m netauto.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after changes.
