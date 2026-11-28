output "fabric_segment_binding" {
  value = "${var.intent_id}:${var.site_code}:vlan=${var.vlan_id}"
}
