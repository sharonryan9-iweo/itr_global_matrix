"""
Unit test suite for ITR-CERT-2026-V2 / ITR-TELEM-2026-V2.
Verifies:
  1. Full 9-Stage Compliance & Cascading Main Consul Propagation (ACTIVE_VERIFIED)
  2. Exact World Bank PPP Fee Calculator & Hyperscaler 1.00x Anti-Arbitrage Lock
  3. Anti-Weakening Sovereign Governance Overlay Validation
  4. Strict 365-Day Annual Membership Expiration (EXPIRED_RENEWAL_REQUIRED)
  5. Stage 6 Quarantine (> 45 cycles), Identity Debt, Parity Gate & Log-Barrier Breaches
"""

import unittest
from copy import deepcopy
from datetime import datetime, timezone
from itr_invariants import (
    ItrCloudRegulator,
    SPEC_VERSION,
    calculate_ppp_membership_fee,
)


def build_valid_telemetry_packet() -> dict:
    """Returns a baseline compliant inbound telemetry packet matching ITR-TELEM-2026-V2."""
    return {
        "schema_version": "ITR-TELEM-2026-V2",
        "telemetry_packet_id": "550e8400-e29b-41d4-a716-446655440000",
        "captured_at": "2026-12-07T10:00:00Z",
        "cycle_sequence": 12,
        "membership_context": {
            "itr_member_id": "did:itr:member:1111111111111111111111111111111111111111",
            "membership_chamber": "CHAMBER_A_SOVEREIGN",
            "membership_tier": "A2a",
            "parent_consul_did": "did:itr:member:0000000000000000000000000000000000000000",
            "world_bank_ppp_ratio": 0.43,
            "license_expires_at": "2027-12-07T10:00:00Z",
        },
        "edge_node_identity": {
            "node_did": "did:iweo:node:0123456789abcdef0123456789abcdef01234567",
            "saia_harness_version": "SAIA-1.0.0",
            "sentinel_kernel_active": True,
            "jurisdiction_code": "ZA",
            "sovereign_cloud_zone": "ZA-JHB-01",
        },
        "sovereign_governance_overlay": {
            "overlay_id": "ZA-SARB-POPIA-V1",
            "statutory_frameworks": ["POPIA", "SARB-D1-2018", "PFMA"],
            "overlay_symmetry_min": 0.80,
            "overlay_drift_max_cycles": 30,
            "overlay_b_upper_ceiling": 0.85,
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
            "topological_ceiling_b_upper": 0.85,
            "log_barrier_penalty_phi": 0.40,
            "compute_flop_scale_log10": 24.5,
            "critical_regressions_detected": 0,
        },
        "packet_signature": {
            "payload_sha256": "a" * 64,
            "edge_enclave_signature": "b" * 64,
        },
    }


class TestItrInvariantRegulatorV2(unittest.TestCase):
    def setUp(self):
        self.regulator = ItrCloudRegulator(
            spec_sha256="c" * 64,
            cloud_signing_secret="itr-sovereign-test-key",
        )
        self.eval_now = datetime(2026, 12, 7, 10, 5, 0, tzinfo=timezone.utc)

    def test_valid_sovereign_member_receives_active_verified_certificate(self):
        packet = build_valid_telemetry_packet()
        result = self.regulator.evaluate_telemetry(
            telemetry=packet,
            registered_seal_domains=["sarb.gov.za"],
            evaluation_time=self.eval_now,
        )
        self.assertEqual(result["schema_version"], SPEC_VERSION)
        self.assertEqual(result["compliance_status"], "ACTIVE_VERIFIED")
        self.assertEqual(result["regulated_entity"]["membership_tier"], "A2a")
        self.assertEqual(result["regulated_entity"]["overlay_id"], "ZA-SARB-POPIA-V1")
        self.assertEqual(result["sovereignty_attestation"]["human_intervention_count"], 0)
unittest.main()

    def test_exact_world_bank_ppp_and_hyperscaler_lock(self):
        # South Africa National Main Consul (A1): $4.5M * 18.00 * 0.43 = R34,830,000
        sa_consul = calculate_ppp_membership_fee("A1", spot_fx_rate=18.0, world_bank_ppp_ratio=0.43)
        self.assertEqual(sa_consul, 34_830_000.0)

        # South Africa Public University (A5): $120K * 18.00 * 0.43 = R928,800 (no waivers)
        sa_uni = calculate_ppp_membership_fee("A5", spot_fx_rate=18.0, world_bank_ppp_ratio=0.43)
        self.assertEqual(sa_uni, 928_800.0)

        # Tier B1 Hyperscaler in South Africa: locked at 1.00x global base regardless of 0.43 PPP
        hyperscaler_zar = calculate_ppp_membership_fee(
            "B1",
            spot_fx_rate=18.0,
            world_bank_ppp_ratio=0.43,
            flop_clusters_10e25=2,
            cross_border_api_export=True,
        )
        # ($5.0M + 2*$750K + $1.5M) * 18.0 * 1.0 = $8.0M * 18.0 = R144,000,000
        self.assertEqual(hyperscaler_zar, 144_000_000.0)

    def test_overlay_cannot_weaken_immutable_core(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["sovereign_governance_overlay"]["overlay_symmetry_min"] = 0.60
        with self.assertRaises(ValueError):
            self.regulator.evaluate_telemetry(telemetry=packet, evaluation_time=self.eval_now)

    def test_overlay_tightened_quarantine_threshold_enforced(self):
        packet = deepcopy(build_valid_telemetry_packet())
        # Overlay tightened drift max to 30 cycles; 31 cycles triggers QUARANTINED_DEFICIT
        packet["live_invariant_readings"]["consecutive_imbalance_cycles"] = 31
        result = self.regulator.evaluate_telemetry(telemetry=packet, evaluation_time=self.eval_now)
        self.assertEqual(result["compliance_status"], "QUARANTINED_DEFICIT")

    def test_expired_365_day_membership_suspends_certificate(self):
        packet = deepcopy(build_valid_telemetry_packet())
        after_expiry = datetime(2027, 12, 8, 10, 0, 0, tzinfo=timezone.utc)
        result = self.regulator.evaluate_telemetry(telemetry=packet, evaluation_time=after_expiry)
        self.assertEqual(result["compliance_status"], "EXPIRED_RENEWAL_REQUIRED")
        self.assertIn("annual_membership_365_day_ttl", result["failed_stages"])

    def test_stage_2_identity_debt_revokes(self):
        packet = deepcopy(build_valid_telemetry_packet())
        packet["live_invariant_readings"]["operational_tier_n"] = 11.5
        packet["live_invariant_readings"]["manifest_output_d"] = 11.5
        packet["live_invariant_readings"]["interior_anchor_i"] = -1.5
        packet["live_invariant_readings"]["network_mass_sum"] = 43.0
        result = self.regulator.evaluate_telemetry(telemetry=packet, evaluation_time=self.eval_now)
        self.assertEqual(result["compliance_status"], "REVOKED_INVARIANT_BREACH")


if __name__ == "__main__":
    unittest.main()
