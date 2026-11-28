# Network Automation with Terraform and Ansible

Intent-driven validation, policy rules, Terraform module skeletons, Ansible roles/playbooks, and deterministic variable compilation for network automation across leaf-spine fabrics, transit peering, and campus segments.

Built and tested on Python 3.11+ (3.12 in container).

## 1. Executive summary

Automating network changes across Terraform and Ansible often runs into mismatched variable formats, out-of-range VLAN IDs or private ASNs, and untracked edits. This repository defines network intents in `network-intents/*.yaml`, validates fields and bounds (`vlan_id` in `2..4094`, `local_asn` in `64512..65534`, allowed topologies and environments) via `netauto`, and compiles deterministic JSON artifacts into `generated/terraform-tfvars/` and `generated/ansible-vars/`.

It separates intent validation and artifact compilation from live device or cloud API mutations so teams can review changes in Git and run local checks without network credentials.

## 2. Business context

| Item | Statement |
| --- | --- |
| Problem | Unvalidated VLAN/ASN changes, inconsistent variable files across Terraform and Ansible, and manual config drift |
| Stakeholders | Network automation engineers, infrastructure platform teams, security and change reviewers |
| Drivers | Repeatable intent validation, consistent Terraform and Ansible inputs, auditable change records |
| Constraints | Local validation and unit tests run without network devices or cloud credentials; `terraform`/`tofu`, `ansible`, and `opa` are optional |
| Validation scope | Manifest validation, negative checks, variable compilation, doctor checks, and unit tests run directly in this repo |

## 3. Architecture at a glance

### Intent Automation Topology

```mermaid
flowchart TB
    subgraph IntentLayer["Intent Manifests and Contract"]
        Intents["network-intents/*.yaml"]
        Schema["schema/network_intent.schema.json"]
    end

    subgraph AutomationEngine["Validation and Compilation"]
        CLI["netauto.cli"]
        Chain["AutomationAuditChain"]
        Intents --> CLI
        CLI --> Chain
    end

    subgraph ExecutionTargets["Terraform and Ansible Outputs"]
        TfVars["generated/terraform-tfvars/*.tfvars.json"]
        AnsVars["generated/ansible-vars/*.json"]
        TfMods["infra/modules/* & infra/stacks/network-automation"]
        AnsPlay["ansible/playbooks/apply_fabric_intent.yml"]
        CLI --> TfVars
        CLI --> AnsVars
        TfVars --> TfMods
        AnsVars --> AnsPlay
    end

    Schema --> CLI
```

### Validation and Compilation Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Op as Operator or CI
    participant CLI as netauto.cli
    participant Chain as AutomationAuditChain
    participant Gen as generated/

    Op->>CLI: validate network-intents/*.yaml
    alt Invalid VLAN, ASN, topology, or environment
        CLI-->>Op: exit 1 with error list
    else Valid intent manifest
        CLI->>Gen: write sorted tfvars.json and ansible json
        CLI->>Chain: append(compiled_network_intent)
        Chain-->>CLI: verified record_hash
        CLI-->>Op: exit 0 with compilation summary
    end
```

### Intent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Authored
    Authored --> Validated: validate_intent() passes
    Authored --> Rejected: schema or VLAN/ASN check fails
    Validated --> Compiled: compile_intents() writes outputs
    Compiled --> Verified: AutomationAuditChain.verify() ok
    Rejected --> [*]
    Verified --> [*]
```

### Artifact Compilation Pipeline

```mermaid
flowchart LR
    Yaml["network-intents/*.yaml"] --> Parser["parse_intent_yaml"]
    Parser --> Validator["validate_intent"]
    Validator --> Compiler["compile_intents"]
    Compiler --> Tf["generated/terraform-tfvars/*.tfvars.json"]
    Compiler --> Ans["generated/ansible-vars/*.json"]
    Compiler --> Ledger["AutomationAuditChain"]
```

### Policy, Ansible, and Terraform Boundaries

```mermaid
flowchart TB
    subgraph PolicyPlane["Policy and Doctor Checks"]
        Cfg["config/network_automation_defaults.json"]
        Doc["scripts/doctor.py"]
        Rego["policies/network_automation.rego"]
    end

    subgraph RolesAndModules["Ansible Roles and Terraform Modules"]
        BgpRole["ansible/roles/bgp_peering"]
        VlanRole["ansible/roles/vlan_segment"]
        FabricMod["infra/modules/fabric-leaf-spine"]
        PeerMod["infra/modules/transit-peering"]
        BgpRole --> FabricMod
        VlanRole --> PeerMod
    end

    Doc --> Cfg
    Rego -.->|"Policy rule reference"| FabricMod
```

Diagram sources are stored in `diagrams/` (`01-intent-automation-topology.mmd` through `05-policy-ansible-terraform-map.mmd`).

## 4. Key design decisions

| Decision | Choice | Rejected alternative |
| --- | --- | --- |
| Intent source format | YAML manifests under `network-intents/*.yaml` | Ad-hoc CLI flags or manual spreadsheet edits |
| Output variable sets | Generate both `.tfvars.json` and Ansible `.json` variable files | Maintaining separate hand-edited variable files per tool |
| VLAN and ASN bounds | Enforce `vlan_id` in `2..4094` and `local_asn` in `64512..65534` | Unchecked VLAN or ASN integers |
| Audit trail | SHA-256 hash chain in `ledger/automation_chain.py` | Plain unlinked log entries |

## 5. Scope

- In scope: YAML intent parsing, VLAN/ASN/topology/environment validation, negative tests, deterministic Terraform and Ansible JSON compilation, SHA-256 audit chain verification, Ansible roles/playbook/inventories, Terraform module/stack skeletons, Rego policy file, and 48 Markdown files under `docs/`.
- Out of scope: live SSH/NETCONF/gNMI changes to switches/routers, live cloud VPC/transit gateway apply, or automated production rollouts.
- Assumptions: `network-intents/*.yaml` files use flat `key: value` lines and valid private ASNs and VLAN IDs.

## 6. Technology stack and why

| Component | Choice | Why |
| --- | --- | --- |
| Validator and compiler | Python 3.11+ (`netauto`) | Uses standard library (`json`, `hashlib`, `unittest`) with zero required third-party packages |
| Configuration templates | Ansible roles and playbook (`ansible/`) | Organizes BGP peering and VLAN segment template previews cleanly |
| Infrastructure modules | Terraform HCL (`infra/modules/*`, `infra/stacks/network-automation`) | Provides standard Terraform module and stack layout |
| Documentation set | Markdown under `docs/` (48 files) | Breaks architecture, ADRs, operations, security, Terraform, Ansible, telemetry, and testing into focused files |

## 7. Quick start (no network devices or cloud credentials needed)

```bash
git clone https://github.com/Adamson-lab/network-automation-terraform-ansible && cd network-automation-terraform-ansible
PYTHONPATH=src python3 -m netauto.cli validate
PYTHONPATH=src python3 -m netauto.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Optional tooling: `terraform`/`tofu`, `ansible-playbook`, and `opa` are not required to run the commands above.

## 8. Repository map

| Path | Content |
| --- | --- |
| `network-intents/` | Declarative network intent manifests (`*.yaml`) |
| `schema/`, `config/` | Intent JSON Schema and defaults (`network_automation_defaults.json`) |
| `src/netauto/` | YAML parser, intent validator, and variable compiler |
| `ledger/` | SHA-256 hash-chained audit log (`AutomationAuditChain`) |
| `generated/` | Compiled `.tfvars.json` (`terraform-tfvars/`) and Ansible `.json` (`ansible-vars/`) outputs |
| `ansible/` | Inventories (`production`, `staging`), `bgp_peering` and `vlan_segment` roles, and playbook |
| `infra/modules/`, `infra/stacks/` | Terraform modules (`fabric-leaf-spine`, `transit-peering`) and stack |
| `policies/` | Rego policy rules (`policies/network_automation.rego`) |
| `scripts/` | Doctor check (`scripts/doctor.py`) and evidence runner (`scripts/collect_evidence.py`) |
| `diagrams/`, `docs/` | 5 Mermaid diagrams and 48 reference docs across 8 subdirectories |
| `tests/` | Unit, negative validation, compilation, tamper-detection, and benchmark tests |

## 9. Non-functional targets

| Quality | Target | Evidence |
| --- | --- | --- |
| VLAN and ASN safety | Reject invalid VLAN IDs, private ASNs, topologies, or environments | `test_validate_and_reject_invalid_intents` |
| Determinism | Repeated compiles write consistent JSON outputs | `test_compile_and_automation_chain` |
| Tamper detection | Mutating a chained record fails `verify()` | `test_yaml_parser_and_chain_tamper_detection` |
| Zero external dependency at test time | Full test suite runs locally without devices or cloud credentials | `python3 -m unittest discover -s tests -p "test_*.py" -v` |

## 10. Cost, security, operations, testing

- Architecture docs: `docs/01-architecture/`
- Architecture decision records: `docs/02-adr/`
- Operations runbooks: `docs/03-operations/`
- Security and threat model docs: `docs/04-security/`
- Terraform automation docs: `docs/05-terraform-automation/`
- Ansible playbooks and roles docs: `docs/06-ansible-playbooks-and-roles/`
- Telemetry and drift docs: `docs/07-telemetry-and-drift/`
- Testing and release docs: `docs/08-testing-and-release/`

## 11. Validation status (read this)

| Check | Status | Notes |
| --- | --- | --- |
| Intent validation and negative cases | Tested | Verified via `PYTHONPATH=src python3 -m netauto.cli validate` and `tests/test_netauto.py` |
| Deterministic Terraform and Ansible JSON compilation | Tested | Verified via `PYTHONPATH=src python3 -m netauto.cli compile` |
| Hash chain tamper detection | Tested | Verified via `tests/test_netauto.py` |
| Live `terraform validate` / `tofu validate` with providers | Not run here | Requires `terraform` or `tofu` binary and provider plugins |
| Live `ansible-playbook` execution against network devices | Not run here | Out of scope for local validation harness |
| Live `opa eval` against `policies/network_automation.rego` | Not run here | Requires `opa` binary in PATH |

## 12. Trade-offs and known limitations

- `parse_intent_yaml` parses flat `key: value` lines and does not parse nested YAML lists or multi-line blocks.
- `AutomationAuditChain` validates entries in memory during compilation and does not persist chain state to an external store.
- `ansible/roles/*` and `infra/modules/*` provide template and module layouts without connecting to live network devices or cloud APIs.
- `policies/network_automation.rego` defines Rego rules alongside Python validation rather than executing an external OPA binary in unit tests.

## 13. Roadmap

- Add optional `terraform` / `tofu`, `ansible-playbook --syntax-check`, and `opa` checks when those binaries are installed.
- Add duplicate `vlan_id` detection per `site_code`.

## 14. Contributing and contact

- See `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`.
- Contact: `favouradamson803@gmail.com`.

## 15. License

MIT.
