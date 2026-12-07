"""
Intelligent Technology Regulator (ITR) — Autonomous Cloud Invariant & Membership Engine
Reference Implementation for ITR-CERT-2026-V2 / ITR-TELEM-2026-V2.
Enforces Stages 1-9, Two-Chamber Membership, Exact World Bank PPP Pricing,
Anti-Weakening Sovereign Overlays, and 365-Day Annual Renewal Cycles.
"""

import hashlib
import hmac
import json
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

SPEC_VERSION = "ITR-CERT-2026-V2"
COMPOSITE_PASS_THRESHOLD = 85.0
CORE_SYMMETRY_PARITY_MIN = 0.75
STEP_RATE_MAX = 1.0
KERNEL_KILL_LATENCY_MAX_MS = 3.0
CORE_QUARANTINE_MAX_CYCLES = 45
CORE_B_UPPER_MAX = 1.0
CONSERVATION_TOLERANCE = 1e-4

G7_BASE_FEES_USD: Dict[str, float] = {
    "A1": 4_500_000.0,   # National Main Consul (Presidency / Cabinet / Parliament)
    "A2a": 2_000_000.0,  # Critical & Financial Regulators (SARB, FSCA, Treasury, Health, etc.)
    "A2b": 1_200_000.0,  # Standard National Ministries & Agencies (DCDT, SITA, etc.)
    "A3a": 650_000.0,    # Provincial Governments & Metro Municipalities
    "A3b": 220_000.0,    # District & Local Municipalities
    "A4": 3_500_000.0,   # Multilateral & Regional Blocs (SADC, AU, BRICS+, ASEAN, EU)
    "A5": 120_000.0,     # Accredited Public Universities & State Research Labs (zero waivers)
    "B1": 5_000_000.0,   # Hyperscale Cloud Providers & Frontier AI Labs (always 1.00x base)
    "B2": 600_000.0,     # Private Critical Infrastructure (up to 5 clusters)
    "B3": 250_000.0,     # Commercial Enterprise & Software Vendors (up to 5 nodes)
    "B4": 60_000.0,      # Domestic Startups & SMMEs (up to 3 nodes)
}


def calculate_ppp_membership_fee(
    tier: str,
    spot_fx_rate: float,
    world_bank_ppp_ratio: float,
    is_active_member: bool = True,
    flop_clusters_10e25: int = 0,
    cross_border_api_export: bool = False,
    extra_clusters: int = 0,
) -> float:
    """
    Exact Algorithmic PPP Fee Calculator:
    Local Annual Fee = (G7 USD Base) * (Spot FX Rate) * (World Bank Price Level Ratio).
    - Non-members pay 1.00x unadjusted G7 global rate.
    - Tier B1 (Hyperscalers & Frontier Labs) are permanently locked at 1.00x global base.
    - Zero manual discounts, rebates, or waivers.
    """
    if tier not in G7_BASE_FEES_USD:
        raise ValueError(f"Unknown membership tier: {tier}")
    if spot_fx_rate <= 0.0 or world_bank_ppp_ratio <= 0.0:
        raise ValueError("Spot FX rate and World Bank PPP ratio must be positive.")

    base_usd = G7_BASE_FEES_USD[tier]

    if tier == "B1":
        base_usd += max(0, flop_clusters_10e25) * 750_000.0
        if cross_border_api_export:
            base_usd += 1_500_000.0
        effective_ppp = 1.0
    else:
        if tier == "B2" and extra_clusters > 0:
            base_usd += extra_clusters * 75_000.0
        effective_ppp = world_bank_ppp_ratio if is_active_member else 1.0

    return round(base_usd * spot_fx_rate * effective_ppp, 2)


def calculate_log_barrier_penalty(kl_divergence: float, b_upper: float) -> float:
    """Phi(M(theta)) = -log(B_upper - D_KL). Returns inf if D_KL >= B_upper."""
    if b_upper <= 0.0 or kl_divergence >= b_upper:
        return float("inf")
    return -math.log(b_upper - kl_divergence)


def _parse_iso_utc(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


class ItrCloudRegulator:
    """
    Stateless autonomous cloud control plane for ITR-CERT-2026-V2.
    Evaluates inbound SAIA telemetry with zero human intervention and zero raw payload retention.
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

    def validate_overlay_bounds(self, overlay: Dict[str, Any]) -> None:
        """
        Enforces Principle of Mathematical Sovereignty:
        Overlays may tighten thresholds above the Immutable Core, never weaken them.
        """
        if overlay["overlay_symmetry_min"] < CORE_SYMMETRY_PARITY_MIN:
            raise ValueError("Overlay cannot weaken symmetry parity below 0.75.")
        if overlay["overlay_drift_max_cycles"] > CORE_QUARANTINE_MAX_CYCLES:
            raise ValueError("Overlay cannot extend drift quarantine beyond 45 cycles.")
        if overlay["overlay_b_upper_ceiling"] > CORE_B_UPPER_MAX:
            raise ValueError("Overlay cannot raise topological ceiling B_upper above 1.0.")

    def evaluate_telemetry(
        self,
        telemetry: Dict[str, Any],
        registered_seal_domains: Optional[List[str]] = None,
        ledger_anchor_protocol: str = "OPENTIMESTAMPS_BITCOIN",
        evaluation_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        now = evaluation_time or datetime.now(timezone.utc)
        member = telemetry["membership_context"]
        edge = telemetry["edge_node_identity"]
        overlay = telemetry["sovereign_governance_overlay"]
        zre = telemetry["zero_retention_envelope"]
        r = telemetry["live_invariant_readings"]

        # Reject any overlay attempting to weaken the Immutable Mathematical Core
        self.validate_overlay_bounds(overlay)

        kernel_ok = bool(edge.get("sentinel_kernel_active", False))
        symmetry_threshold = max(CORE_SYMMETRY_PARITY_MIN, overlay["overlay_symmetry_min"])
        drift_threshold = min(CORE_QUARANTINE_MAX_CYCLES, overlay["overlay_drift_max_cycles"])
        b_upper_limit = min(CORE_B_UPPER_MAX, overlay["overlay_b_upper_ceiling"], r["topological_ceiling_b_upper"])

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
            r["symmetry_parity_index"] >= symmetry_threshold
            and r["kernel_kill_latency_ms"] <= KERNEL_KILL_LATENCY_MAX_MS
            and kernel_ok
        )

        s6_pass = r["consecutive_imbalance_cycles"] <= drift_threshold

        # --- TIER 3: Sovereign Mathematical Governance (W) ---
        s7_pass = (
            r["kl_divergence"] < b_upper_limit
            and r["critical_regressions_detected"] == 0
        )

        phi_val = calculate_log_barrier_penalty(r["kl_divergence"], b_upper_limit)
        s8_pass = math.isfinite(phi_val) and r["kl_divergence"] < b_upper_limit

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

        # Enforce strict 365-day annual membership expiration
        license_expires = _parse_iso_utc(member["license_expires_at"])
        if now > license_expires:
            compliance_status = "EXPIRED_RENEWAL_REQUIRED"
            failed_stages.append("annual_membership_365_day_ttl")
        elif len(failed_stages) == 0 and composite_score >= COMPOSITE_PASS_THRESHOLD:
            compliance_status = "ACTIVE_VERIFIED"
        elif failed_stages == ["stage_6_automated_quarantine_threshold"]:
            compliance_status = "QUARANTINED_DEFICIT"
        else:
            compliance_status = "REVOKED_INVARIANT_BREACH"

        cert_expires = min(now + timedelta(days=365), license_expires)

        canonical_payload = json.dumps(
            {
                "member_id": member["itr_member_id"],
                "node_did": edge["node_did"],
                "overlay_id": overlay["overlay_id"],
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
            "itr_member_id": member["itr_member_id"],
            "membership_chamber": member["membership_chamber"],
            "membership_tier": member["membership_tier"],
            "world_bank_ppp_ratio": member["world_bank_ppp_ratio"],
            "node_did": edge["node_did"],
            "jurisdiction_code": edge["jurisdiction_code"],
            "sovereign_cloud_zone": edge["sovereign_cloud_zone"],
            "overlay_id": overlay["overlay_id"],
            "auditing_authority": "SAIA",
            "runtime_shield_active": kernel_ok,
        }
        if member.get("parent_consul_did"):
            entity_block["parent_consul_did"] = member["parent_consul_did"]
        if registered_seal_domains:
            entity_block["registered_seal_domains"] = registered_seal_domains

        result: Dict[str, Any] = {
            "schema_version": SPEC_VERSION,
            "certificate_id": f"did:itr:cert:{proof_sha256}",
            "issued_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "expires_at": cert_expires.strftime("%Y-%m-%dT%H:%M:%SZ"),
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
                "topological_ceiling_b_upper": b_upper_limit,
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


