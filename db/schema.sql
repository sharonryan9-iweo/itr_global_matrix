-- ============================================================================
-- INTELLIGENT TECHNOLOGY REGULATOR (ITR) — NEON TECH POSTGRESQL SCHEMA
-- Specification Version: ITR-CERT-2026-V1
-- Mandate: Zero-Retention Proof Persistence (0 Bytes Raw Payload / Weights)
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Regulated Entities & Sovereign Membership Registry
CREATE TABLE IF NOT EXISTS itr_regulated_entities (
    node_did VARCHAR(128) PRIMARY KEY CHECK (node_did ~ '^did:iweo:node:[a-f0-9]{40}$'),
    organization_name VARCHAR(255) NOT NULL,
    jurisdiction_code VARCHAR(5) NOT NULL CHECK (jurisdiction_code ~ '^[A-Z]{2,5}$'),
    scope_tier VARCHAR(32) NOT NULL CHECK (
        scope_tier IN (
            'NATIONAL_MINISTRY',
            'MULTILATERAL_BLOC',
            'CRITICAL_INFRASTRUCTURE',
            'ENTERPRISE_SYSTEM'
        )
    ),
    membership_tier VARCHAR(8) NOT NULL CHECK (membership_tier IN ('A1', 'A2a', 'A2b', 'A3', 'A4', 'A5')),
    overlay_id VARCHAR(64) NOT NULL,
    registered_seal_domains TEXT[] NOT NULL DEFAULT '{}',
    icit_architect_token VARCHAR(128) CHECK (
        icit_architect_token IS NULL OR icit_architect_token ~ '^did:icit:engineer:[a-f0-9]{40}$'
    ),
    annual_fee_local NUMERIC(18, 2) NOT NULL CHECK (annual_fee_local >= 0),
    currency_code VARCHAR(3) NOT NULL DEFAULT 'USD',
    world_bank_ppp_ratio NUMERIC(6, 4) NOT NULL CHECK (world_bank_ppp_ratio > 0 AND world_bank_ppp_ratio <= 1.0000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Cryptographic Compliance Certificates (12-Month Active Cycle)
CREATE TABLE IF NOT EXISTS itr_compliance_certificates (
    certificate_id VARCHAR(128) PRIMARY KEY CHECK (certificate_id ~ '^did:itr:cert:[a-f0-9]{64}$'),
    node_did VARCHAR(128) NOT NULL REFERENCES itr_regulated_entities(node_did) ON DELETE RESTRICT,
    schema_version VARCHAR(32) NOT NULL DEFAULT 'ITR-CERT-2026-V1' CHECK (schema_version = 'ITR-CERT-2026-V1'),
    compliance_status VARCHAR(32) NOT NULL CHECK (
        compliance_status IN (
            'ACTIVE_VERIFIED',
            'QUARANTINED_DEFICIT',
            'REVOKED_INVARIANT_BREACH',
            'EXPIRED_RENEWAL_REQUIRED'
        )
    ),
    auditing_authority VARCHAR(16) NOT NULL DEFAULT 'SAIA' CHECK (auditing_authority = 'SAIA'),
    runtime_shield_active BOOLEAN NOT NULL,

    -- Zero-Retention & Zero-Intervention Locks (Database-Enforced)
    volatile_ram_only BOOLEAN NOT NULL DEFAULT TRUE CHECK (volatile_ram_only = TRUE),
    persistent_bytes_retained INTEGER NOT NULL DEFAULT 0 CHECK (persistent_bytes_retained = 0),
    raw_payload_transmitted BOOLEAN NOT NULL DEFAULT FALSE CHECK (raw_payload_transmitted = FALSE),
    human_intervention_count INTEGER NOT NULL DEFAULT 0 CHECK (human_intervention_count = 0),

    -- Core Iweo Mathematical Invariants Snapshot
    composite_integrity_score NUMERIC(5, 2) NOT NULL CHECK (composite_integrity_score >= 0.00 AND composite_integrity_score <= 100.00),
    critical_regressions INTEGER NOT NULL CHECK (critical_regressions >= 0),
    operational_tier_n NUMERIC(5, 3) NOT NULL CHECK (operational_tier_n >= 0.000 AND operational_tier_n <= 10.000),
    manifest_output_d NUMERIC(8, 4) NOT NULL,
    interior_anchor_i NUMERIC(8, 4) NOT NULL,
    network_conservation_delta NUMERIC(8, 5) NOT NULL,
    step_rate_delta_n NUMERIC(5, 3) NOT NULL,
    symmetry_parity_index NUMERIC(5, 4) NOT NULL,
    kl_divergence NUMERIC(10, 6) NOT NULL,
    topological_ceiling_b_upper NUMERIC(10, 6) NOT NULL CHECK (topological_ceiling_b_upper > 0),
    kernel_kill_latency_ms NUMERIC(6, 3) NOT NULL,
    unresolved_drift_cycles INTEGER NOT NULL CHECK (unresolved_drift_cycles >= 0),

    -- 9-Stage Verification Matrix (JSONB verified against Stage 1-9 sub-levels)
    stage_compliance_matrix JSONB NOT NULL,

    -- Cryptographic & Ledger Provenance
    proof_sha256 CHAR(64) NOT NULL CHECK (proof_sha256 ~ '^[a-f0-9]{64}$'),
    spec_sha256 CHAR(64) NOT NULL CHECK (spec_sha256 ~ '^[a-f0-9]{64}$'),
    cloud_validator_signature TEXT NOT NULL CHECK (char_length(cloud_validator_signature) >= 64),
    ledger_anchor_protocol VARCHAR(32) NOT NULL CHECK (
        ledger_anchor_protocol IN ('OPENTIMESTAMPS_BITCOIN', 'ARWEAVE_PERMAWEB', 'DUAL_ANCHOR')
    ),
    ledger_receipt_id TEXT,

    issued_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL CHECK (expires_at > issued_at)
);

-- 3. Proof-Only Telemetry Stream Log (Lightweight State Transitions — Zero Payloads)
CREATE TABLE IF NOT EXISTS itr_telemetry_proof_log (
    proof_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    node_did VARCHAR(128) NOT NULL REFERENCES itr_regulated_entities(node_did) ON DELETE RESTRICT,
    certificate_id VARCHAR(128) REFERENCES itr_compliance_certificates(certificate_id),
    adjudicated_status VARCHAR(32) NOT NULL,
    composite_integrity_score NUMERIC(5, 2) NOT NULL,
    symmetry_parity_index NUMERIC(5, 4) NOT NULL,
    step_rate_delta_n NUMERIC(5, 3) NOT NULL,
    unresolved_drift_cycles INTEGER NOT NULL,
    proof_sha256 CHAR(64) NOT NULL CHECK (proof_sha256 ~ '^[a-f0-9]{64}$'),
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_itr_certs_node_did ON itr_compliance_certificates(node_did);
CREATE INDEX idx_itr_certs_status ON itr_compliance_certificates(compliance_status);
CREATE INDEX idx_itr_telemetry_node_time ON itr_telemetry_proof_log(node_did, evaluated_at DESC);
