output "peering_policy_binding" {
  value = "${var.topology}:asn=${var.local_asn}:env=${var.environment}"
}
