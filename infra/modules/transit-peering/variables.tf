variable "topology" {
  type        = string
  description = "Network topology type"
}

variable "local_asn" {
  type        = number
  description = "Private autonomous system number (64512..65534)"
}

variable "environment" {
  type        = string
  description = "Target deployment environment (staging or production)"
}
