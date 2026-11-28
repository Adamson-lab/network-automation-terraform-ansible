terraform {
  required_version = ">= 1.6.0"
}

module "fabric" {
  source    = "../../modules/fabric-leaf-spine"
  intent_id = "net-lagos-ls-100"
  site_code = "los01"
  vlan_id   = 100
}

module "peering" {
  source      = "../../modules/transit-peering"
  topology    = "leaf-spine"
  local_asn   = 65100
  environment = "production"
}

output "network_automation_summary" {
  value = "${module.fabric.fabric_segment_binding} | ${module.peering.peering_policy_binding}"
}
