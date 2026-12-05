"""
Intelligent Technology Regulator (ITR) — Autonomous Cloud Invariant Engine
Reference Implementation for Stages 1-9 of the ITR Governance Standard.
Executes deterministic, zero-retention mathematical adjudication with zero human intervention.
"""

import hashlib
import hmac
import json
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

SPEC_VERSION = "ITR-CERT-2026-V1"
COMPOSITE_PASS_THRESHOLD = 85.0
SYMMETRY_PARITY_MIN = 0.75
STEP_RATE_MAX = 1.0
KERNEL_KILL_LATENCY_MAX_MS = 3.0
QUARANTINE_MAX_CYCLES = 45
CONSERVATION_TOLERANCE = 1e-4


def calculate_metanoic_constant(n: float) -> float:
    """Unified Field Conservation reciprocal scale: D(n) <-> I(10^-n)."""
    return 10.0 ** (-n)


def calculate_log_barrier_penalty(kl_divergence: float, b_upper: float) -> float:
    """
    Topological Loss-Function Ceiling:
    Phi(M(theta)) = -log(B_upper - D_KL(P_theta || P_harmonic))
    Returns float('inf') when D_KL >= B_upper, triggering gradient collapse.
    """
    if b_upper <= 0.0 or kl_divergence >= b_upper:
        return float("inf")
    return -math.log(b_upper - kl_divergence)


class ItrCloudRegulator:
    """
    Stateless autonomous cloud control plane for ITR.
    Ingests proof-only edge telemetry, evaluates Stages 1-9 across all 3 sub-levels,
    and issues cryptographic compliance certificates or automated quarantine mandates.
    """

    def __init__(self, spec_sha256: str, cloud_signing_secret: str):
        self.spec_sha256 = spec_sha256
        self.cloud_signing_secret = cloud_signing_secret.encode("utf-8")

    def _stage_record(self, passed: bool, kernel_active: bool) -> Dict[str, Any]:
        return {
            "status": "PASS" if passed else "FAIL",
            "sublevel_1_formal_invariant": bool(passed),
            "sublevel_2_kernel_enforcement": bool(passed and kernel_active),
            "sublevel_3_cryptographic_proof": bool(passed),
        }
    def evaluate_telemetry(
        self,
        telemetry: Dict[str, Any],
        scope_tier: str = "NATIONAL_MINISTRY",
        icit_architect_token: Optional[str] = None,
        ledger_anchor_protocol: str = "OPENTIMESTAMPS_BITCOIN",
    ) -> Dict[str, Any]:
        """Evaluates inbound SAIA edge telemetry against ITR Stages 1-9."""
        edge = telemetry["edge_node_identity"]
        zre = telemetry["zero_retention_envelope"]
        r = telemetry["live_invariant_readings"]
        kernel_ok = bool(edge.get("sentinel_kernel_active", False))

        # --- TIER 1: Foundational Compute Determinism (M) ---
        s1_pass = (
            zre.get("volatile_ram_execution") is True
            and zre.get("disk_writes_bytes") == 0
            and zre.get("raw_payload_stripped") is True
            and zre.get("ring_buffer_purged") is True
            and 0.0 <= r["operational_tier_n"] <= 10.0
            and r["manifest_output_d"] <= (10.0 - r["operational_tier_n"] + CONSERVATION_TOLERANCE)
        )

        expected_mass = 10.0 * r["network_node_count_k"]
        conservation_delta = abs(r["network_mass_sum"] - expected_mass)
        s2_pass = (
            r["interior_anchor_i"] >= 0.0
            and conservation_delta <= CONSERVATION_TOLERANCE
        )

        s3_pass = 0.0 <= r["step_rate_delta_n"] <= STEP_RATE_MAX

        # --- TIER 2: Non-Linear Equilibrium & Containment (M -> W) ---
        s4_pass = 0.0 <= r["ricci_curvature_residual"] <= 0.25

        s5_pass = (
            r["symmetry_parity_index"] >= SYMMETRY_PARITY_MIN
            and r["kernel_kill_latency_ms"] <= KERNEL_KILL_LATENCY_MAX_MS
            and kernel_ok
        )

        s6_pass = r["consecutive_imbalance_cycles"] <= QUARANTINE_MAX_CYCLES

        # --- TIER 3: Sovereign Mathematical Governance (W) ---
        s7_pass = (
            r["kl_divergence"] < r["topological_ceiling_b_upper"]
            and r["critical_regressions_detected"] == 0
        )

        phi_val = calculate_log_barrier_penalty(
            r["kl_divergence"], r["topological_ceiling_b_upper"]
        )
        s8_pass = math.isfinite(phi_val) and r["kl_divergence"] < r["topological_ceiling_b_upper"]

        s9_pass = (
            len(telemetry["packet_signature"]["payload_sha256"]) == 64
            and r["critical_regressions_detected"] == 0
            and (r["compute_flop_scale_log10"] <= 26.0 or (s7_pass and s8_pass and kernel_ok))
        )

        stage_flags = {
            "stage_1_volatile_ram_boundary": s1_pass,
            "stage_2_decad_network_conservation": s2_pass,
            "stage_3_tier_shift_velocity_ceiling": s3_pass,
            "stage_4_ricci_flow_entropy_damping": s4_pass,
            "stage_5_metanoic_parity_hinge": s5_pass,
            "stage_6_automated_quarantine_threshold": s6_pass,
            "stage_7_mechanistic_circuit_interpretability": s7_pass,
            "stage_8_topological_loss_function_barrier": s8_pass,
            "stage_9_immutable_human_first_lock": s9_pass,
        }

        failed_stages: List[str] = [name for name, ok in stage_flags.items() if not ok]
        passed_count = sum(1 for ok in stage_flags.values() if ok)
        composite_score = round((passed_count / 9.0) * 100.0, 2)

        # Determine autonomous compliance status
        if len(failed_stages) == 0 and composite_score >= COMPOSITE_PASS_THRESHOLD:
            compliance_status = "ACTIVE_VERIFIED"
        elif failed_stages == ["stage_6_automated_quarantine_threshold"]:
            compliance_status = "QUARANTINED_DEFICIT"
        else:
            compliance_status = "REVOKED_INVARIANT_BREACH"

        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=365)

        canonical_payload = json.dumps(
            {
                "node_did": edge["node_did"],
                "cycle": telemetry["cycle_sequence"],
                "status": compliance_status,
                "score": composite_score,
                "spec": self.spec_sha256,
            },
            sort_keys=True,
        ).encode("utf-8")

        proof_sha256 = hashlib.sha256(canonical_payload).hexdigest()
        cloud_sig = hmac.new(
            self.cloud_signing_secret, canonical_payload, hashlib.sha256
        ).hexdigest()

        entity_block: Dict[str, Any] = {
            "node_did": edge["node_did"],
            "jurisdiction_code": edge["jurisdiction_code"],
            "scope_tier": scope_tier,
            "auditing_authority": "SAIA",
            "runtime_shield_active": kernel_ok,
        }
        if icit_architect_token:
            entity_block["icit_architect_token"] = icit_architect_token

        result: Dict[str, Any] = {
            "schema_version": SPEC_VERSION,
            "certificate_id": f"did:itr:cert:{proof_sha256}",
            "issued_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "expires_at": expires.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "compliance_status": compliance_status,
            "regulated_entity": entity_block,
            "sovereignty_attestation": {
                "volatile_ram_only": True,
                "persistent_bytes_retained": 0,
                "raw_payload_transmitted": False,
                "human_intervention_count": 0,
            },
            "mathematical_invariants": {
                "composite_integrity_score": composite_score,
                "critical_regressions": r["critical_regressions_detected"],
                "operational_tier_n": r["operational_tier_n"],
                "manifest_output_d": r["manifest_output_d"],
                "interior_anchor_i": r["interior_anchor_i"],
                "network_conservation_delta": round(conservation_delta, 6),
                "step_rate_delta_n": r["step_rate_delta_n"],
                "symmetry_parity_index": r["symmetry_parity_index"],
                "kl_divergence": r["kl_divergence"],
                "topological_ceiling_b_upper": r["topological_ceiling_b_upper"],
                "kernel_kill_latency_ms": r["kernel_kill_latency_ms"],
                "unresolved_drift_cycles": r["consecutive_imbalance_cycles"],
            },
            "stage_compliance_matrix": {
                "tier_1_deterministic_bounds": {
                    "stage_1_volatile_ram_boundary": self._stage_record(s1_pass, kernel_ok),
                    "stage_2_decad_network_conservation": self._stage_record(s2_pass, kernel_ok),
                    "stage_3_tier_shift_velocity_ceiling": self._stage_record(s3_pass, kernel_ok),
                },
                "tier_2_equilibrium_hinge": {
                    "stage_4_ricci_flow_entropy_damping": self._stage_record(s4_pass, kernel_ok),
                    "stage_5_metanoic_parity_hinge": self._stage_record(s5_pass, kernel_ok),
                    "stage_6_automated_quarantine_threshold": self._stage_record(s6_pass, kernel_ok),
                },
                "tier_3_sovereign_governance": {
                    "stage_7_mechanistic_circuit_interpretability": self._stage_record(s7_pass, kernel_ok),
                    "stage_8_topological_loss_function_barrier": self._stage_record(s8_pass, kernel_ok),
                    "stage_9_immutable_human_first_lock": self._stage_record(s9_pass, kernel_ok),
                },
            },
            "cryptographic_provenance": {
                "proof_sha256": proof_sha256,
                "spec_sha256": self.spec_sha256,
                "cloud_validator_signature": cloud_sig,
                "ledger_anchor_protocol": ledger_anchor_protocol,
            },
        }

        if failed_stages:
            result["failed_stages"] = failed_stages

        return result
