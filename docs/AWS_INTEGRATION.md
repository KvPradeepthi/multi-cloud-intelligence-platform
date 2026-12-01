# AWS Integration Guide

## Overview

**Multi-Cloud Intelligence Platform** integrates with AWS services via `boto3` / `botocore` (backend) and `@aws-sdk/client-*` (frontend utilities) to monitor compute, storage, database, billing, and security posture.

## Supported AWS Services

- **Compute & Serverless:** EC2 (`describe_instances`), Lambda (`list_functions`)
- **Database:** RDS (`describe_db_instances`)
- **Storage:** S3 (`list_buckets`, versioning, encryption, public access block)
- **Cost & Billing:** AWS Cost Explorer (`get_cost_and_usage`, `get_cost_forecast`)
- **Security & Governance:** IAM (`list_users`, `list_roles`), CloudTrail (`lookup_events`), Security Hub (`get_findings`), CloudWatch (`get_metric_statistics`), STS (`get_caller_identity`)

## Recommended Read-Only IAM Policy

Create a dedicated least-privilege IAM user or IAM Role rather than using root credentials:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ce:GetCostAndUsage",
        "ce:GetCostForecast",
        "cloudtrail:LookupEvents",
        "cloudwatch:GetMetricStatistics",
        "ec2:DescribeInstances",
        "ec2:DescribeSnapshots",
        "ec2:DescribeVolumes",
        "iam:ListUsers",
        "iam:ListRoles",
        "lambda:ListFunctions",
        "rds:DescribeDBInstances",
        "s3:ListAllMyBuckets",
        "s3:GetBucketLocation",
        "s3:GetBucketVersioning",
        "s3:GetEncryptionConfiguration",
        "s3:GetBucketPublicAccessBlock",
        "securityhub:GetFindings",
        "sts:GetCallerIdentity"
      ],
      "Resource": "*"
    }
  ]
}
```

## Credential Handling & Best Practices

- **Backend (Recommended):** Attach an IAM Role to your compute environment (ECS/EC2/Lambda) or configure `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` in `backend/.env` for local development.
- **Browser Session Storage:** Frontend credential inputs in `src/lib/aws/credentials.ts` use `sessionStorage` by default so temporary keys do not persist across browser restarts.
- **Never commit credentials** to version control, and rotate IAM keys periodically.
