"""
Intelligent Technology Regulator (ITR) — Autonomous Cloud Control Plane API
Portal: https://itr.iweology.io
Spec Version: ITR-CERT-2026-V1

Executes machine-speed, zero-retention regulatory verification against
reference/python/itr_invariants.py and persists cryptographic proofs to Neon Tech.
"""

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
from typing import Any, Dict, List, Optional

import asyncpg
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

# Import canonical Stage 1-9 invariants from your verified reference module
from reference.python.itr_invariants import (
    SPEC_VERSION,
    ITRRegulator,
    calculate_ppp_membership_fee,
)

DATABASE_URL = os.getenv("NEON_DATABASE_URL", "")
CLOUD_SIGNING_SECRET = os.getenv("ITR_CLOUD_SIGNING_SECRET", "dev-ephemeral-signing-key-replace-in-prod")
ACTIVE_SPEC_SHA256 = os.getenv(
    "ITR_SPEC_SHA256",
    hashlib.sha256(SPEC_VERSION.encode("utf-8")).hexdigest(),
)

app = FastAPI(
    title="Intelligent Technology Regulator (ITR) Cloud Control Plane",
    version="1.0.0",
    description="Autonomous, zero-retention mathematical regulatory API (Stages 1–9).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://iweology.io", "https://iweology.io", "https://iweology.io"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

regulator = ITRRegulator()
db_pool: Optional[asyncpg.Pool] = None


@app.on_event("startup")
async def startup_db() -> None:
    global db_pool
    if DATABASE_URL:
        db_pool = await asyncpg.create_pool(dsn=DATABASE_URL, min_size=1, max_size=10)


@app.on_event("shutdown")
async def shutdown_db() -> None:
    global db_pool
    if db_pool:
        await db_pool.close()


# ---------------------------------------------------------------------------
# Request & Response Models (Strict Zero-Retention Enforcement)
# ---------------------------------------------------------------------------

class TelemetryEvaluationRequest(BaseModel):
    node_did: str = Field(..., pattern=r"^did:iweo:node:[a-f0-9]{40}$")
    jurisdiction_code: str = Field(..., pattern=r"^[A-Z]{2,5}$")
    scope_tier: str = Field(
        ...,
        pattern=r"^(NATIONAL_MINISTRY|MULTILATERAL_BLOC|CRITICAL_INFRASTRUCTURE|ENTERPRISE_SYSTEM)$",
    )
    membership_tier: str = Field(..., pattern=r"^(A1|A2a|A2b|A3|A4|A5)$")
    overlay_id: str = Field(..., min_length=3, max_length=64)
    registered_seal_domains: List[str] = Field(default_factory=list)
    runtime_shield_active: bool
    icit_architect_token: Optional[str] = Field(
        default=None, pattern=r"^did:icit:engineer:[a-f0-9]{40}$"
    )
    sovereignty_attestation: Dict[str, Any]
    mathematical_invariants: Dict[str, Any]
    stage_compliance_matrix: Dict[str, Any]
    ledger_anchor_protocol: str = Field(
        default="OPENTIMESTAMPS_BITCOIN",
        pattern=r"^(OPENTIMESTAMPS_BITCOIN|ARWEAVE_PERMAWEB|DUAL_ANCHOR)$",
    )
    ledger_receipt_id: Optional[str] = None

    @field_validator("sovereignty_attestation")
    @classmethod
    def enforce_zero_retention(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        if v.get("volatile_ram_only") is not True:
            raise ValueError("Stage 1 Breach: volatile_ram_only must be True.")
        if v.get("persistent_bytes_retained") != 0:
            raise ValueError("Stage 1 Breach: persistent_bytes_retained must be strictly 0.")
        if v.get("raw_payload_transmitted") is not False:
            raise ValueError("Zero-Retention Breach: raw_payload_transmitted must be False.")
        if v.get("human_intervention_count") != 0:
            raise ValueError("Autonomous Mandate Breach: human_intervention_count must be 0.")
        return v


# ---------------------------------------------------------------------------
# Core Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
async def health_check() -> Dict[str, Any]:
    return {
        "status": "OPERATIONAL",
        "entity": "ITR (Intelligent Technology Regulator)",
        "spec_version": SPEC_VERSION,
        "spec_sha256": ACTIVE_SPEC_SHA256,
        "zero_retention_mode": True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/v1/membership/quote")
async def get_ppp_membership_quote(
    tier: str = Query(..., pattern=r"^(A1|A2a|A2b|A3|A4|A5)$"),
    spot_fx_rate: float = Query(1.0, gt=0.0),
    world_bank_ppp_ratio: float = Query(1.0, gt=0.0, le=1.0),
    currency_code: str = Query("USD", pattern=r"^[A-Z]{3}$"),
) -> Dict[str, Any]:
    """
    Calculates exact annual ITR membership fee using World Bank PPP ratio
    and spot FX rate with zero-discount rate parity.
    """
    try:
        local_fee = calculate_ppp_membership_fee(
            tier=tier,
            spot_fx_rate=spot_fx_rate,
            world_bank_ppp_ratio=world_bank_ppp_ratio,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "spec_version": SPEC_VERSION,
        "membership_tier": tier,
        "currency_code": currency_code,
        "spot_fx_rate": spot_fx_rate,
        "world_bank_ppp_ratio": world_bank_ppp_ratio,
        "annual_fee_local": round(local_fee, 2),
        "rate_parity_enforced": True,
        "waivers_permitted": False,
    }


@app.post("/v1/telemetry/evaluate")
async def evaluate_telemetry_proof(payload: TelemetryEvaluationRequest) -> Dict[str, Any]:
    """
    Autonomous Stage 1–9 adjudication endpoint.
    Receives proof-only telemetry from SAIA / iWEOIDtech and returns a
    cryptographically signed ITR compliance certificate.
    """
    eval_now = datetime.now(timezone.utc)
    packet = payload.model_dump()

    try:
        certificate = regulator.evaluate_telemetry(
            telemetry=packet,
            registered_seal_domains=payload.registered_seal_domains,
            evaluation_time=eval_now,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"ITR Invariant Rejection: {exc}") from exc

    # Canonical SHA-256 fingerprint & HMAC cloud validator signature
    canonical_bytes = json.dumps(certificate, sort_keys=True, separators=(",", ":")).encode("utf-8")
    proof_sha256 = hashlib.sha256(canonical_bytes).hexdigest()
    cloud_sig = hmac.new(
        CLOUD_SIGNING_SECRET.encode("utf-8"),
        canonical_bytes,
        hashlib.sha256,
    ).hexdigest()

    certificate["cryptographic_provenance"] = {
        "proof_sha256": proof_sha256,
        "spec_sha256": ACTIVE_SPEC_SHA256,
        "cloud_validator_signature": cloud_sig,
        "ledger_anchor_protocol": payload.ledger_anchor_protocol,
        "ledger_receipt_id": payload.ledger_receipt_id,
    }

    # Persist proof-only record to Neon Tech PostgreSQL (if configured)
    if db_pool is not None:
        inv = certificate["mathematical_invariants"]
        issued_dt = datetime.fromisoformat(certificate["issued_at"])
        expires_dt = datetime.fromisoformat(certificate["expires_at"])

        async with db_pool.acquire() as conn:
            async with conn.transaction():
                await conn.execute(
                    """
                    INSERT INTO itr_compliance_certificates (
                        certificate_id, node_did, schema_version, compliance_status,
                        auditing_authority, runtime_shield_active,
                        volatile_ram_only, persistent_bytes_retained,
                        raw_payload_transmitted, human_intervention_count,
                        composite_integrity_score, critical_regressions,
                        operational_tier_n, manifest_output_d, interior_anchor_i,
                        network_conservation_delta, step_rate_delta_n,
                        symmetry_parity_index, kl_divergence,
                        topological_ceiling_b_upper, kernel_kill_latency_ms,
                        unresolved_drift_cycles, stage_compliance_matrix,
                        proof_sha256, spec_sha256, cloud_validator_signature,
                        ledger_anchor_protocol, ledger_receipt_id,
                        issued_at, expires_at
                    ) VALUES (
                        $1, $2, $3, $4, 'SAIA', $5,
                        TRUE, 0, FALSE, 0,
                        $6, $7, $8, $9, $10,
                        $11, $12, $13, $14, $15, $16, $17, $18::jsonb,
                        $19, $20, $21, $22, $23, $24, $25
                    )
                    ON CONFLICT (certificate_id) DO UPDATE SET
                        compliance_status = EXCLUDED.compliance_status,
                        composite_integrity_score = EXCLUDED.composite_integrity_score,
                        unresolved_drift_cycles = EXCLUDED.unresolved_drift_cycles,
                        proof_sha256 = EXCLUDED.proof_sha256,
                        cloud_validator_signature = EXCLUDED.cloud_validator_signature
                    """,
                    certificate["certificate_id"],
                    payload.node_did,
                    SPEC_VERSION,
                    certificate["compliance_status"],
                    payload.runtime_shield_active,
                    inv["composite_integrity_score"],
                    inv["critical_regressions"],
                    inv["operational_tier_n"],
                    inv["manifest_output_d"],
                    inv["interior_anchor_i"],
                    inv["network_conservation_delta"],
                    inv["step_rate_delta_n"],
                    inv["symmetry_parity_index"],
                    inv["kl_divergence"],
                    inv["topological_ceiling_b_upper"],
                    inv["interior_anchor_i"],
                    inv["network_conservation_delta"],
                    inv["step_rate_delta_n"],
                    inv["symmetry_parity_index"],
                    inv["kl_divergence"],
                    inv["topological_ceiling_b_upper"],
                    inv["kernel_kill_latency_ms"],
                    inv["unresolved_drift_cycles"],
                    json.dumps(certificate["stage_compliance_matrix"]),
                    proof_sha256,
                    ACTIVE_SPEC_SHA256,
                    cloud_sig,
                    payload.ledger_anchor_protocol,
                    payload.ledger_receipt_id,
                    issued_dt,
                    expires_dt,
                )

                await conn.execute(
                    """
                    INSERT INTO itr_telemetry_proof_log (
                        node_did, certificate_id, adjudicated_status,
                        composite_integrity_score, symmetry_parity_index,
                        step_rate_delta_n, unresolved_drift_cycles, proof_sha256
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    """,
                    payload.node_did,
                    certificate["certificate_id"],
                    certificate["compliance_status"],
                    inv["composite_integrity_score"],
                    inv["symmetry_parity_index"],
                    inv["step_rate_delta_n"],
                    inv["unresolved_drift_cycles"],
                    proof_sha256,
                )

    return certificate


@app.get("/v1/certificates/{certificate_id}")
async def verify_certificate(certificate_id: str) -> Dict[str, Any]:
    """
    Public regulatory verification lookup for ministries, central banks,
    and enterprise procurement teams.
    """
    if db_pool is None:
        raise HTTPException(status_code=503, detail="Database pool not initialized.")

    async with db_pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT
                c.certificate_id, c.node_did, c.schema_version, c.compliance_status,
                c.composite_integrity_score, c.critical_regressions,
                c.symmetry_parity_index, c.unresolved_drift_cycles,
                c.proof_sha256, c.spec_sha256, c.ledger_anchor_protocol,
                c.ledger_receipt_id, c.issued_at, c.expires_at,
                e.organization_name, e.jurisdiction_code, e.scope_tier,
                e.membership_tier, e.overlay_id
            FROM itr_compliance_certificates c
            JOIN itr_regulated_entities e ON c.node_did = e.node_did
            WHERE c.certificate_id = $1
            """,
            certificate_id,
        )

    if not row:
        raise HTTPException(status_code=404, detail="ITR Certificate ID not found.")

    now_utc = datetime.now(timezone.utc)
    status = row["compliance_status"]
    if row["expires_at"] <= now_utc and status == "ACTIVE_VERIFIED":
        status = "EXPIRED_RENEWAL_REQUIRED"

    return {
        "certificate_id": row["certificate_id"],
        "schema_version": row["schema_version"],
        "compliance_status": status,
        "regulated_entity": {
            "node_did": row["node_did"],
            "organization_name": row["organization_name"],
            "jurisdiction_code": row["jurisdiction_code"],
            "scope_tier": row["scope_tier"],
            "membership_tier": row["membership_tier"],
            "overlay_id": row["overlay_id"],
        },
        "verified_metrics": {
            "composite_integrity_score": float(row["composite_integrity_score"]),
            "critical_regressions": row["critical_regressions"],
            "symmetry_parity_index": float(row["symmetry_parity_index"]),
            "unresolved_drift_cycles": row["unresolved_drift_cycles"],
        },
        "cryptographic_provenance": {
            "proof_sha256": row["proof_sha256"],
            "spec_sha256": row["spec_sha256"],
            "ledger_anchor_protocol": row["ledger_anchor_protocol"],
            "ledger_receipt_id": row["ledger_receipt_id"],
        },
        "issued_at": row["issued_at"].isoformat(),
        "expires_at": row["expires_at"].isoformat(),
    }
