"""Unit tests for srt/connector/s3.py"""

import importlib.util
import os
import unittest
from unittest import mock

from sglang.srt.connector import create_remote_connector
from sglang.srt.connector.s3 import S3Connector
from sglang.test.ci.ci_register import register_cpu_ci
from sglang.test.test_utils import CustomTestCase
from sglang.version import __version__

register_cpu_ci(est_time=2, suite="base-a-test-cpu")

_HAS_BOTO3 = importlib.util.find_spec("boto3") is not None


@unittest.skipUnless(_HAS_BOTO3, "boto3 is not installed")
class TestS3Connector(CustomTestCase):
    def test_client_uses_env_endpoint_and_sglang_user_agent(self):
        """S3-compatible stores are reached through AWS_ENDPOINT_URL, so the client
        must not pin an endpoint, and every request must carry the sglang token."""
        env = {
            "AWS_ENDPOINT_URL": "https://s3.example-region.example.com",
            "AWS_DEFAULT_REGION": "example-region",
        }
        with mock.patch.dict(os.environ, env):
            with create_remote_connector("s3://bucket/model") as connector:
                self.assertIsInstance(connector, S3Connector)
                self.assertEqual(
                    connector.client.meta.endpoint_url,
                    "https://s3.example-region.example.com",
                )
                self.assertEqual(
                    connector.client.meta.config.user_agent_extra,
                    f"sglang/{__version__}",
                )


if __name__ == "__main__":
    unittest.main()
