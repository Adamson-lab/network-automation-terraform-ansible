# ADR 0002: Dual Outputs for Terraform and Ansible

Compiles both `.tfvars.json` and Ansible `.json` variable files from each validated intent.

## Reference

- Intent manifests live in `network-intents/*.yaml` and follow `schema/network_intent.schema.json`.
- Defaults live in `config/network_automation_defaults.json`.
- Run `PYTHONPATH=src python3 -m netauto.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after changes.
