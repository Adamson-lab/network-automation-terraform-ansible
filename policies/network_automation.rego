package netauto.fabric

import rego.v1

default allow := false

allow if {
	input.topology in {"leaf-spine", "transit-peering", "campus-fabric"}
	input.environment in {"staging", "production"}
	input.vlan_id >= 2
	input.vlan_id <= 4094
	input.local_asn >= 64512
	input.local_asn <= 65534
}
