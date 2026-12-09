from __future__ import annotations

import importlib
import os
import sys
import types
import unittest
from unittest.mock import patch

from scripts.durable_ingestion_spec import DurableIngestionError


class FakeFastMCP:
    def __init__(self, name):
        self.name = name
        self.registered = {}

    def tool(self):
        def register(function):
            self.registered[function.__name__] = function
            return function
        return register

    def run(self, transport="stdio"):
        raise AssertionError("server run is not part of an import-time test")


class DurableIngestionMCPServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake_server = FakeFastMCP("test")
        mcp_module = types.ModuleType("mcp")
        server_module = types.ModuleType("mcp.server")
        fastmcp_module = types.ModuleType("mcp.server.fastmcp")
        fastmcp_module.FastMCP = lambda name: cls.fake_server
        cls.modules_patch = patch.dict(sys.modules, {
            "mcp": mcp_module,
            "mcp.server": server_module,
            "mcp.server.fastmcp": fastmcp_module,
        })
        cls.modules_patch.start()
        sys.modules.pop("tools.durable_ingestion_mcp_server", None)
        cls.adapter = importlib.import_module("tools.durable_ingestion_mcp_server")

    @classmethod
    def tearDownClass(cls):
        sys.modules.pop("tools.durable_ingestion_mcp_server", None)
        cls.modules_patch.stop()

    def test_only_five_read_only_tools_are_registered(self):
        expected = {
            "ssg_durable_ledger_capabilities",
            "ssg_durable_ledger_checkpoint_state",
            "ssg_durable_ledger_lease_state",
            "ssg_durable_ledger_dead_letter_counts",
            "ssg_durable_ledger_idempotency_status",
        }
        self.assertEqual(set(self.fake_server.registered), expected)
        self.assertFalse(any(any(word in name for word in ("write", "mutate", "ingest", "worker", "sink"))
                             for name in self.fake_server.registered))

    def test_capabilities_keep_live_flags_and_accounting_separate(self):
        with patch.dict(os.environ, {
            "SSG_WORKERS_ENABLED": "false",
            "SSG_LIVE_EXECUTION_ENABLED": "false",
            "SSG_MAX_SPEND_USD": "0.00",
        }):
            result = self.adapter.ssg_durable_ledger_capabilities()
        self.assertIn('"mutations_available": false', result)
        self.assertIn('"live_sinks_available": false', result)
        self.assertIn('"global_verified_cycles": 0', result)
        self.assertIn('"global_verified_conversions": "NOT_ESTABLISHED"', result)

    def test_database_inspection_fails_closed_when_workers_enabled(self):
        with patch.dict(os.environ, {
            "SSG_WORKERS_ENABLED": "true",
            "SSG_LIVE_EXECUTION_ENABLED": "false",
            "SSG_MAX_SPEND_USD": "0.00",
            "SSG_DURABLE_LEDGER_PATH": "/tmp/does-not-matter.sqlite3",
        }):
            with self.assertRaises(DurableIngestionError):
                self.adapter._inspector()

    def test_missing_database_path_is_rejected_without_initialization(self):
        with patch.dict(os.environ, {
            "SSG_WORKERS_ENABLED": "false",
            "SSG_LIVE_EXECUTION_ENABLED": "false",
            "SSG_MAX_SPEND_USD": "0.00",
        }, clear=True):
            with self.assertRaisesRegex(RuntimeError, "SSG_DURABLE_LEDGER_PATH"):
                self.adapter._inspector()


if __name__ == "__main__":
    unittest.main()
