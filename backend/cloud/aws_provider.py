"""
AWS Provider Implementation
Production-grade AWS cloud provider for multi-cloud abstraction.
"""

from datetime import datetime, timedelta
import logging
from typing import Any, Dict, List, Optional, Union

from botocore.config import Config as BotoConfig

from .provider_abstraction import (
    BaseCloudProvider,
    CloudCredentials,
    CloudProvider,
    CloudResource,
    ResourceType,
)

logger = logging.getLogger(__name__)

DEFAULT_BOTO_CONFIG = BotoConfig(
    retries={"max_attempts": 3, "mode": "standard"},
    connect_timeout=5,
    read_timeout=15,
)


class AWSProvider(BaseCloudProvider):
    """
    AWS Cloud Provider Implementation.
    Implements BaseCloudProvider interface for AWS with resilient boto3 clients.
    """

    def __init__(
        self,
        credentials: Optional[Union[CloudCredentials, str]] = None,
        region: str = "us-east-1",
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
    ):
        if isinstance(credentials, CloudCredentials):
            creds_obj = credentials
        else:
            effective_region = credentials if isinstance(credentials, str) else region
            creds_dict: Dict[str, str] = {}
            if access_key:
                creds_dict["access_key"] = access_key
            if secret_key:
                creds_dict["secret_key"] = secret_key
            creds_obj = CloudCredentials(
                provider=CloudProvider.AWS,
                credentials=creds_dict,
                region=effective_region,
            )

        super().__init__(creds_obj)
        self.provider_name = CloudProvider.AWS.value
        self.access_key = self.credentials.credentials.get("access_key") or access_key
        self.secret_key = self.credentials.credentials.get("secret_key") or secret_key
        self.boto3_client = None
        self._authenticated = False

    def _client_kwargs(self) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = {
            "region_name": self.region,
            "config": DEFAULT_BOTO_CONFIG,
        }
        if self.access_key and self.secret_key:
            kwargs["aws_access_key_id"] = self.access_key
            kwargs["aws_secret_access_key"] = self.secret_key
        return kwargs

    def authenticate(self) -> bool:
        """Authenticate with AWS."""
        try:
            logger.info(f"Authenticating with AWS region: {self.region}")
            import boto3

            self.boto3_client = boto3.client("ec2", **self._client_kwargs())
            self._authenticated = True
            logger.info("AWS authentication successful")
            return True
        except ImportError:
            logger.error("boto3 not installed")
            return False
        except Exception as e:
            logger.error(f"AWS authentication failed: {e}")
            return False

    def list_resources(self, resource_type: ResourceType) -> List[CloudResource]:
        """List AWS resources by unified ResourceType."""
        if resource_type == ResourceType.COMPUTE:
            return self.list_compute_resources()
        if resource_type == ResourceType.STORAGE:
            return self.list_storage_resources()
        if resource_type == ResourceType.DATABASE:
            return self.list_database_resources()
        return []

    def get_resource(self, resource_id: str) -> Optional[CloudResource]:
        """Get a specific EC2 resource by ID."""
        if not self._authenticated:
            return None
        try:
            import boto3

            ec2 = boto3.client("ec2", **self._client_kwargs())
            response = ec2.describe_instances(InstanceIds=[resource_id])
            for reservation in response.get("Reservations", []):
                for inst in reservation.get("Instances", []):
                    tags = {t["Key"]: t["Value"] for t in inst.get("Tags", []) if "Key" in t}
                    launch_time = inst.get("LaunchTime")
                    return CloudResource(
                        id=inst["InstanceId"],
                        name=tags.get("Name", inst["InstanceId"]),
                        type=ResourceType.COMPUTE,
                        provider=CloudProvider.AWS,
                        region=inst.get("Placement", {}).get("AvailabilityZone", self.region),
                        status=inst.get("State", {}).get("Name", "unknown"),
                        metadata={"instance_type": inst.get("InstanceType")},
                        tags=tags,
                        created_at=launch_time.isoformat() if hasattr(launch_time, "isoformat") else "",
                        cost_per_month=0.0,
                    )
        except Exception as e:
            logger.error(f"Error getting AWS resource {resource_id}: {e}")
        return None

    def get_resource_metrics(self, resource_id: str) -> Dict[str, Any]:
        """Return placeholder or CloudWatch resource metrics structure."""
        return {
            "resource_id": resource_id,
            "cpu_utilization": 0.0,
            "memory_utilization": 0.0,
            "network_in": 0.0,
            "network_out": 0.0,
        }

    def list_compute_resources(self) -> List[CloudResource]:
        """List EC2 instances."""
        if not self._authenticated:
            logger.warning("AWS provider not authenticated")
            return []

        try:
            logger.info(f"Fetching EC2 instances from {self.region}")
            import boto3

            ec2 = boto3.resource("ec2", region_name=self.region)
            resources: List[CloudResource] = []

            for instance in ec2.instances.all():
                tags_list = getattr(instance, "tags", None) or []
                tags = {t["Key"]: t["Value"] for t in tags_list if isinstance(t, dict) and "Key" in t}
                fallback_name = tags_list[0].get("Value") if tags_list and isinstance(tags_list[0], dict) else instance.id
                launch_time = getattr(instance, "launch_time", None)
                created_at = launch_time.isoformat() if hasattr(launch_time, "isoformat") else ""
                resources.append(
                    CloudResource(
                        id=instance.id,
                        name=tags.get("Name", fallback_name or instance.id),
                        type=ResourceType.COMPUTE,
                        provider=CloudProvider.AWS,
                        status=instance.state["Name"],
                        region=self.region,
                        tags=tags,
                        created_at=created_at,
                        cost_per_month=0.0,
                        metadata={
                            "instance_type": getattr(instance, "instance_type", None),
                            "launch_time": created_at or None,
                            "public_ip": getattr(instance, "public_ip_address", None),
                            "private_ip": getattr(instance, "private_ip_address", None),
                        },
                    )
                )

            return resources
        except Exception as e:
            logger.error(f"Error fetching EC2 instances: {e}")
            return []

    def list_storage_resources(self) -> List[CloudResource]:
        """List S3 buckets."""
        if not self._authenticated:
            logger.warning("AWS provider not authenticated")
            return []

        try:
            logger.info("Fetching S3 buckets")
            import boto3

            s3 = boto3.client("s3", **self._client_kwargs())
            resources: List[CloudResource] = []

            response = s3.list_buckets()
            for bucket in response.get("Buckets", []):
                creation_date = bucket.get("CreationDate")
                created_at = creation_date.isoformat() if hasattr(creation_date, "isoformat") else ""
                resources.append(
                    CloudResource(
                        id=bucket["Name"],
                        name=bucket["Name"],
                        type=ResourceType.STORAGE,
                        provider=CloudProvider.AWS,
                        status="active",
                        region=self.region,
                        tags={},
                        created_at=created_at,
                        cost_per_month=0.0,
                        metadata={"creation_date": created_at or None},
                    )
                )

            return resources
        except Exception as e:
            logger.error(f"Error fetching S3 buckets: {e}")
            return []

    def list_database_resources(self) -> List[CloudResource]:
        """List RDS databases."""
        if not self._authenticated:
            logger.warning("AWS provider not authenticated")
            return []

        try:
            logger.info(f"Fetching RDS databases from {self.region}")
            import boto3

            rds = boto3.client("rds", **self._client_kwargs())
            resources: List[CloudResource] = []

            response = rds.describe_db_instances()
            for db in response.get("DBInstances", []):
                create_time = db.get("InstanceCreateTime")
                created_at = create_time.isoformat() if hasattr(create_time, "isoformat") else ""
                resources.append(
                    CloudResource(
                        id=db["DBInstanceIdentifier"],
                        name=db["DBInstanceIdentifier"],
                        type=ResourceType.DATABASE,
                        provider=CloudProvider.AWS,
                        status=db["DBInstanceStatus"],
                        region=db.get("AvailabilityZone", self.region),
                        tags={},
                        created_at=created_at,
                        cost_per_month=0.0,
                        metadata={
                            "engine": db["Engine"],
                            "engine_version": db["EngineVersion"],
                            "allocated_storage": db["AllocatedStorage"],
                            "db_instance_class": db["DBInstanceClass"],
                        },
                    )
                )

            return resources
        except Exception as e:
            logger.error(f"Error fetching RDS databases: {e}")
            return []

    def get_cost_data(self, start_date: Optional[Any] = None, end_date: Optional[str] = None, days: int = 30) -> Dict[str, Any]:
        """Get cost data from AWS Cost Explorer."""
        if not self._authenticated:
            logger.warning("AWS provider not authenticated")
            return {}

        if isinstance(start_date, int):
            days = start_date
            start_date = None

        try:
            logger.info(f"Fetching cost data for last {days} days")
            import boto3

            ce = boto3.client("ce", **self._client_kwargs())

            if start_date and end_date:
                period_start = str(start_date)
                period_end = str(end_date)
            else:
                end_dt = datetime.utcnow().date()
                start_dt = end_dt - timedelta(days=days)
                period_start = start_dt.isoformat()
                period_end = end_dt.isoformat()

            response = ce.get_cost_and_usage(
                TimePeriod={"Start": period_start, "End": period_end},
                Granularity="DAILY",
                Metrics=["UnblendedCost"],
            )

            return {
                "provider": "aws",
                "region": self.region,
                "period_days": days,
                "cost_data": response.get("ResultsByTime", []),
            }
        except Exception as e:
            logger.error(f"Error fetching cost data: {e}")
            return {}

    def get_security_findings(self) -> List[Dict[str, Any]]:
        """Get security findings from AWS Security Hub."""
        if not self._authenticated:
            logger.warning("AWS provider not authenticated")
            return []

        try:
            logger.info(f"Fetching security findings from {self.region}")
            import boto3

            securityhub = boto3.client("securityhub", **self._client_kwargs())

            response = securityhub.get_findings(
                Filters={"RecordState": [{"Value": "ACTIVE", "Comparison": "EQUALS"}]}
            )

            findings = []
            for finding in response.get("Findings", []):
                findings.append(
                    {
                        "id": finding["Id"],
                        "title": finding["Title"],
                        "severity": finding["Severity"]["Label"],
                        "status": finding["RecordState"],
                        "resource_type": finding["Resources"][0]["Type"] if finding.get("Resources") else "Unknown",
                        "description": finding.get("Description", ""),
                    }
                )

            return findings
        except Exception as e:
            logger.error(f"Error fetching security findings: {e}")
            return []

    def get_audit_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get CloudTrail audit logs."""
        if not self._authenticated:
            return []
        try:
            import boto3

            cloudtrail = boto3.client("cloudtrail", **self._client_kwargs())
            response = cloudtrail.lookup_events(MaxResults=min(limit, 50))
            return response.get("Events", [])
        except Exception as e:
            logger.error(f"Error fetching CloudTrail audit logs: {e}")
            return []

    def health_check(self) -> bool:
        """Verify AWS STS identity or authentication status."""
        try:
            import boto3

            sts = boto3.client("sts", **self._client_kwargs())
            sts.get_caller_identity()
            return True
        except Exception as e:
            logger.warning(f"AWS health check failed: {e}")
            return False

    def get_resource_count(self) -> Dict[str, int]:
        """Get count of resources by type."""
        try:
            compute = len(self.list_compute_resources())
            storage = len(self.list_storage_resources())
            database = len(self.list_database_resources())

            return {
                "compute": compute,
                "storage": storage,
                "database": database,
                "total": compute + storage + database,
            }
        except Exception as e:
            logger.error(f"Error getting resource count: {e}")
            return {"compute": 0, "storage": 0, "database": 0, "total": 0}
