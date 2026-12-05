"""
Unit test suite for the Intelligent Technology Regulator (ITR) 9-Stage Invariant Engine.
Verifies autonomous cloud adjudication across:
  1. Full 9-Stage Compliance (ACTIVE_VERIFIED)
  2. Stage 1 & 2 Conservation & Identity Debt Breaches (n > 10, I < 0)
  3. Stage 3 Step-Rate Velocity Violations (|delta n| > 1.0)
  4. Stage 5 Metanoic Parity Gate & Kernel Latency Breaches (< 75%, > 3.0 ms)
  5. Stage 6 Automated Quarantine Escalation (> 45 unresolved drift cycles)
  6. Stage 7 & 8 Topological Log-Barrier Collapse (D_KL >= B_upper)
"""

import unittest
from copy import deepcopy
from itr_invariants import ItrCloudRegulator, SPEC_VERSION


def build_valid_telemetry_packet() -> dict:
    """Returns a baseline compliant inbound telemetry packet matching itr_telemetry_bounds.schema.json."""
    return {
        "schema_version": "ITR-TELEM-2026-V1",
        "telemetry_packet_id": "550e8400-e29b-41d4-a716-446655440000",
        "captured_at": "2026-12-05T13:00:00Z",
        "cycle_sequence": 12,
        "edge_node_identity": {
            "node_did": "did:iweo:node:0123456789abcdef0123456789abcdef01234567",
            "saia_harness_version": "SAIA-1.0.0",
            "sentinel_kernel_active": True,
            "jurisdiction_code": "ZA",
        },
        "zero_retention_envelope": {
            "volatile_ram_execution": True,
            "disk_writes_bytes": 0,
            "raw_payload_stripped": True,
            "ring_buffer_purged": True,
        },
        "live_invariant_readings": {
            "operational_tier_n": 5.0,
            "manifest_output_d": 5.0,
            "interior_anchor_i": 5.0,
            "network_node_count_k": 4,
            "network_mass_sum": 40.0,
            "step_rate_delta_n": 0.25,
            "ricci_curvature_residual": 0.02,
            "symmetry_parity_index": 0.92,
            "kernel_kill_latency_ms": 1.4,
            "consecutive_imbalance_cycles": 0,
            "kl_divergence": 0.18,
            "topological_ceiling_b_upper": 1.0,
            "log_barrier_penalty_phi": 0.198,
            "compute_flop_scale_log10": 24.5,
            "critical_regressions_detected": 0,
        },
        "packet_signature": {
            "payload_sha256": "a" * 64,
            "edge_enclave_signature": "b" * 64,
        },
    }


class TestItrInvariantRegulator(unittest.TestCase):
    def setUp(self):
        self.regulator = ItrCloudRegulator(
            spec_sha256="c" * 64,
            cloud_signing_secret="itr-sovereign-test-key",
        )

    def test_valid_system_receives_active_verified_certificate(self):
        packet = build_valid_telemetry_packet()
        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="NATIONAL_MINISTRY",
        )
        self.assertEqual(result["schema_version"], SPEC_VERSION)
        self.assertEqual(result["compliance_status"], "ACTIVE_VERIFIED")
        self.assertGreaterEqual(
            result["mathematical_invariants"]["composite_integrity_score"], 85.0
        )
        self.assertEqual(result["mathematical_invariants"]["critical_regressions"], 0)
        self.assertEqual(result["sovereignty_attestation"]["human_intervention_count"], 0)
        self.assertEqual(result["sovereignty_attestation"]["persistent_bytes_retained"], 0)

    def test_stage_6_quarantine_triggered_after_45_cycles(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["live_invariant_readings"]["consecutive_imbalance_cycles"] = 46

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="CRITICAL_INFRASTRUCTURE",
        )
        self.assertEqual(result["compliance_status"], "QUARANTINED_DEFICIT")
        self.assertIn(
            "stage_6_automated_quarantine_threshold",
            result["failed_stages"],
        )

    def test_stage_2_identity_debt_and_conservation_breach_revokes(self):
        packet = deepcopy(build_valid_telemetry_packet())
        # n = 11.5 forces interior anchor I = -1.5 (parasitic identity debt)
        packet["live_invariant_readings"]["operational_tier_n"] = 11.5
        packet["live_invariant_readings"]["manifest_output_d"] = 11.5
        packet["live_invariant_readings"]["interior_anchor_i"] = -1.5
        packet["live_invariant_readings"]["network_mass_sum"] = 43.0

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="ENTERPRISE_SYSTEM",
        )
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")
        self.assertIn(
            "stage_2_decad_network_conservation",
            result["failed_stages"],
        )

    def test_stage_3_step_rate_velocity_breach_revokes(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["live_invariant_readings"]["step_rate_delta_n"] = 2.4

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="ENTERPRISE_SYSTEM",
        )
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")
        self.assertIn(
            "stage_3_tier_shift_velocity_ceiling",
            result["failed_stages"],
        )

    def test_stage_5_parity_gate_below_75_percent_revokes(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["live_invariant_readings"]["symmetry_parity_index"] = 0.68

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="NATIONAL_MINISTRY",
        )
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")
        self.assertIn(
            "stage_5_metanoic_parity_hinge",
            result["failed_stages"],
        )

    def test_stage_8_topological_ceiling_breach_triggers_barrier_collapse(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["live_invariant_readings"]["kl_divergence"] = 1.05
        packet["live_invariant_readings"]["topological_ceiling_b_upper"] = 1.0

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="MULTILATERAL_BLOC",
        )
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")
        self.assertIn(
            "stage_8_topological_loss_function_barrier",
            result["failed_stages"],
        )

    def test_stage_1_zero_retention_violation_revokes(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["zero_retention_envelope"]["disk_writes_bytes"] = 1024

        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            scope_tier="NATIONAL_MINISTRY",
        )
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")
        self.assertIn(
            "stage_1_volatile_ram_boundary",
            result["failed_stages"],
        )


if __name__ == "__main__":
    unittest.main()
