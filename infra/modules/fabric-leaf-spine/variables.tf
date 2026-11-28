variable "intent_id" {
  type        = string
  description = "Network intent identifier"
}

variable "site_code" {
  type        = string
  description = "Site location code"
}

variable "vlan_id" {
  type        = number
  description = "802.1Q VLAN ID (2..4094)"
}
