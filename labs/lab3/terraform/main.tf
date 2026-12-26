terraform {
  required_version = ">= 1.3.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}
provider "aws" {
  region = "us-east-1"
}

# Lab 3 remediation (reviewed manually; see LAB3_REPORT.md, fix table).
# Teaching fixture only: never applied with Terraform, never deployed.

variable "vpc_id" {
  description = "VPC that owns the web security group"
  type        = string
}

variable "internal_cidr" {
  description = "Only network allowed to reach the service (no 0.0.0.0/0)"
  type        = string
  default     = "10.0.0.0/16"
}

data "aws_caller_identity" "current" {}

# 1) S3 bucket: no public ACL (FIX-1), public access block (FIX-2),
#    versioning (FIX-3), SSE-KMS encryption (FIX-4).
resource "aws_s3_bucket" "public_assets" {
  bucket = "demo-public-assets-example-llmsec"
  # FIX-1 (CKV_AWS_20): removed `acl = "public-read"`; objects are private by default.
  tags = { Purpose = "demo" }
}

resource "aws_s3_bucket_public_access_block" "public_assets" {
  # FIX-2 (CKV2_AWS_6): account-level style guard against future public ACLs/policies.
  bucket                  = aws_s3_bucket.public_assets.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "public_assets" {
  # FIX-3 (CKV_AWS_21): recover from accidental overwrite/delete.
  bucket = aws_s3_bucket.public_assets.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_kms_key" "s3" {
  description             = "CMK for the demo assets bucket"
  enable_key_rotation     = true
  deletion_window_in_days = 7
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Sid       = "AccountAdministersKey"
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root" }
      Action    = "kms:*"
      Resource  = "*"
    }]
  })
}

resource "aws_s3_bucket_server_side_encryption_configuration" "public_assets" {
  # FIX-4 (CKV_AWS_145): encrypt objects at rest with a customer-managed KMS key.
  bucket = aws_s3_bucket.public_assets.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.s3.arn
    }
  }
}

# 2) Security group: HTTPS only, from the internal range only (FIX-5),
#    every rule described (FIX-6), egress no longer "all protocols to the world" (FIX-7).
resource "aws_security_group" "open_sg" {
  name        = "web-https-internal"
  description = "HTTPS from the internal network only"
  vpc_id      = var.vpc_id
  ingress {
    description = "HTTPS from the internal network"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [var.internal_cidr]
  }
  egress {
    description = "HTTPS to internal services"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [var.internal_cidr]
  }
}

# 3) IAM: least privilege, read-only on the one bucket (FIX-8).
resource "aws_iam_policy" "admin_policy" {
  name = "DemoAssetsReadOnly"
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Sid    = "ReadDemoAssetsOnly"
      Action = ["s3:GetObject", "s3:ListBucket"],
      Effect = "Allow",
      # Literal ARNs (bucket name is fixed) so the scanner can evaluate the
      # resource scope; an interpolated ARN left 7 IAM rules NOT EVALUATED.
      Resource = [
        "arn:aws:s3:::demo-public-assets-example-llmsec",
        "arn:aws:s3:::demo-public-assets-example-llmsec/*"
      ]
    }]
  })
}
