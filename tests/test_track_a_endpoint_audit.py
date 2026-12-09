from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.track_a_endpoint_audit import (
    DEFAULT_ALLOWED_HOSTS,
    DEFAULT_TRACK_A_TARGETS,
    _path_aligned,
    _validate_url,
    audit_targets,
    load_targets,
    probe_canonical_url,
    scan_files_for_secrets,
    scan_text_for_secrets,
)


class TrackAEndpointAuditTests(unittest.TestCase):
    def test_all_defaults_use_https_and_allowlisted_hosts(self):
        for target in DEFAULT_TRACK_A_TARGETS:
            valid, _, reason = _validate_url(target["url"], set(DEFAULT_ALLOWED_HOSTS), target["expected_path_prefix"])
            self.assertTrue(valid, (target["id"], reason))

    def test_custom_external_host_requires_explicit_allow_host(self):
        target = {"id": "custom", "channel": "test", "url": "https://example.com/path", "expected_path_prefix": "/path"}
        rejected = audit_targets([target])
        self.assertFalse(rejected[0].host_allowed)
        accepted = audit_targets([target], allowed_hosts=set(DEFAULT_ALLOWED_HOSTS) | {"example.com"})
        self.assertTrue(accepted[0].host_allowed)

    def test_rejects_http_credentials_nonstandard_port_and_fragment(self):
        for url in ("http://github.com/a/b", "https://user:pass@github.com/a/b", "https://github.com:8443/a/b", "https://github.com/a/b#fragment"):
            valid, _, _ = _validate_url(url, set(DEFAULT_ALLOWED_HOSTS), "/a/b")
            self.assertFalse(valid, url)

    def test_path_prefix_has_segment_boundary(self):
        self.assertTrue(_path_aligned("/giveaways/item", "/giveaways"))
        self.assertFalse(_path_aligned("/giveaways-evil", "/giveaways"))

    def test_secret_patterns_detect_github_hf_aws_and_private_key(self):
        samples = ("ghp_" + "A" * 30, "hf_" + "B" * 30, "AKIA" + "C" * 16, "-----" + "BEGIN " + "PRIVATE KEY" + "-----")
        for sample in samples:
            self.assertTrue(scan_text_for_secrets(sample))

    def test_repository_scan_finds_text_secret_and_skips_git_and_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.yaml").write_text("token: ghp_" + "A" * 30, encoding="utf-8")
            (root / ".git").mkdir()
            (root / ".git" / "ignored.py").write_text("ghp_" + "B" * 30, encoding="utf-8")
            (root / "image.png").write_bytes(b"\x00ghp_" + b"C" * 30)
            hits = scan_files_for_secrets([root])
            self.assertEqual([str(root / "config.yaml")], hits)

    def test_offline_is_default_and_does_not_call_probe(self):
        with patch("scripts.track_a_endpoint_audit.probe_canonical_url") as probe:
            findings = audit_targets([DEFAULT_TRACK_A_TARGETS[0]])
        probe.assert_not_called()
        self.assertIsNone(findings[0].reachable_and_aligned)

    def test_secret_in_url_blocks_probe(self):
        target = {"id": "secret", "channel": "test", "url": "https://github.com/repo?token=ghp_" + "A" * 30, "expected_path_prefix": "/repo"}
        with patch("scripts.track_a_endpoint_audit.probe_canonical_url") as probe:
            findings = audit_targets([target], probe=True)
        probe.assert_not_called()
        self.assertTrue(findings[0].secret_leak_detected)

    def test_redirect_to_non_allowlisted_host_is_rejected(self):
        with patch("scripts.track_a_endpoint_audit._resolve_public_ip", return_value="93.184.216.34"), patch(
            "scripts.track_a_endpoint_audit._pinned_head_request", return_value=(302, "https://127.0.0.1/private")
        ):
            status, final_url, aligned, note = probe_canonical_url(
                "https://github.com/repo", allowed_hosts=set(DEFAULT_ALLOWED_HOSTS), expected_path_prefix="/repo"
            )
        self.assertIsNone(status)
        self.assertFalse(aligned)
        self.assertIn("allowlisted", note)

    def test_redirect_to_wrong_path_is_rejected(self):
        with patch("scripts.track_a_endpoint_audit._resolve_public_ip", return_value="93.184.216.34"), patch(
            "scripts.track_a_endpoint_audit._pinned_head_request", return_value=(302, "https://github.com/other/repo")
        ):
            status, _, aligned, note = probe_canonical_url(
                "https://github.com/repo", allowed_hosts=set(DEFAULT_ALLOWED_HOSTS), expected_path_prefix="/repo"
            )
        self.assertIsNone(status)
        self.assertFalse(aligned)
        self.assertIn("path", note)

    def test_redirect_chain_final_200_must_match_path(self):
        responses = [(302, "https://github.com/repo/subpath"), (200, None)]
        with patch("scripts.track_a_endpoint_audit._resolve_public_ip", return_value="93.184.216.34"), patch(
            "scripts.track_a_endpoint_audit._pinned_head_request", side_effect=responses
        ):
            status, final_url, aligned, _ = probe_canonical_url(
                "https://github.com/repo", allowed_hosts=set(DEFAULT_ALLOWED_HOSTS), expected_path_prefix="/repo"
            )
        self.assertEqual(status, 200)
        self.assertEqual(final_url, "https://github.com/repo/subpath")
        self.assertTrue(aligned)

    def test_non_public_dns_result_fails_closed(self):
        with patch("scripts.track_a_endpoint_audit._resolve_public_ip", side_effect=OSError("private DNS")):
            status, _, aligned, note = probe_canonical_url(
                "https://github.com/repo", allowed_hosts=set(DEFAULT_ALLOWED_HOSTS), expected_path_prefix="/repo"
            )
        self.assertIsNone(status)
        self.assertFalse(aligned)
        self.assertIn("private DNS", note)

    def test_targets_file_requires_json_array_and_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "targets.json"
            path.write_text(json.dumps({"url": "https://github.com/repo"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_targets(path)
            path.write_text(json.dumps([{"id": "ok", "url": "https://github.com/repo"}]), encoding="utf-8")
            self.assertEqual(load_targets(path)[0]["id"], "ok")


if __name__ == "__main__":
    unittest.main()
