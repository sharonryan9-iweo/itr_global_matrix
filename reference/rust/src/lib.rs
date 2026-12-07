//! Intelligent Technology Regulator (ITR) — Zero-Allocation Kernel Invariant Library
//!
//! Designed for eBPF/XDP kernel hooks and volatile-RAM runtime perimeters.
//! Enforces Stages 1-9 of `ITR-CERT-2026-V2` with Sovereign Governance Overlay tightening
//! and strict 365-day membership TTL validation in `#![no_std]` Rust.

#![no_std]

pub const SPEC_VERSION: &str = "ITR-CERT-2026-V2";
pub const SCALE_BPS: u32 = 10_000;

pub const OPERATIONAL_TIER_MAX_BPS: u32 = 100_000; // n = 10.0
pub const CONSERVATION_TOLERANCE_BPS: u32 = 1;     // 0.0001
pub const STEP_RATE_MAX_BPS: u32 = 10_000;         // |delta n| <= 1.0
pub const COMPUTE_FLOP_LOG10_TIER3_THRESHOLD_BPS: u32 = 260_000; // 26.0
pub const RICCI_RESIDUAL_MAX_BPS: u32 = 2_500;     // 0.2500
pub const CORE_SYMMETRY_PARITY_MIN_BPS: u32 = 7_500; // 75.00% immutable floor
pub const KERNEL_KILL_LATENCY_MAX_US: u32 = 3_000; // <= 3.0 ms
pub const CORE_QUARANTINE_MAX_CYCLES: u32 = 45;    // <= 45 cycles immutable ceiling
pub const CORE_B_UPPER_MAX_BPS: u32 = 10_000;      // 1.0000 immutable ceiling
pub const COMPOSITE_PASS_THRESHOLD_BPS: u32 = 8_500; // 85.00%
pub const ANNUAL_RENEWAL_CYCLE_SECS: u64 = 365 * 24 * 60 * 60;

#[repr(u8)]
#[derive(Debug, Copy, Clone, PartialEq, Eq)]
pub enum ComplianceVerdict {
    ActiveVerified = 1,
    QuarantinedDeficit = 2,
    RevokedInvariantBreach = 3,
    ExpiredRenewalRequired = 4,
    InvalidOverlayWeakening = 5,
}

#[repr(C)]
#[derive(Debug, Copy, Clone)]
pub struct KernelTelemetryFrame {
    pub volatile_ram_only: bool,
    pub disk_writes_bytes: u64,
    pub raw_payload_stripped: bool,
    pub sentinel_kernel_active: bool,
    /// Sovereign Governance Overlay parameters (may tighten core, never weaken)
    pub overlay_symmetry_min_bps: u32,
    pub overlay_drift_max_cycles: u32,
    pub overlay_b_upper_ceiling_bps: u32,
    /// Core scalar invariant readings
    pub operational_tier_n_bps: u32,
    pub manifest_output_d_bps: u32,
    pub interior_anchor_i_bps: i32,
    pub network_node_count_k: u32,
    pub network_mass_sum_bps: i64,
    pub step_rate_delta_n_bps: u32,
    pub ricci_curvature_residual_bps: u32,
    pub symmetry_parity_index_bps: u32,
    pub kernel_kill_latency_us: u32,
    pub consecutive_imbalance_cycles: u32,
    pub kl_divergence_bps: u32,
    pub topological_ceiling_b_upper_bps: u32,
    pub compute_flop_scale_log10_bps: u32,
    pub critical_regressions_detected: u32,
    /// Seconds elapsed since 12-month membership/certificate issuance
    pub elapsed_since_issue_secs: u64,
}

#[inline]
pub fn evaluate_kernel_frame(frame: &KernelTelemetryFrame) -> (ComplianceVerdict, u16) {
    // Reject any Sovereign Governance Overlay that weakens the Immutable Mathematical Core
    if frame.overlay_symmetry_min_bps < CORE_SYMMETRY_PARITY_MIN_BPS
        || frame.overlay_drift_max_cycles > CORE_QUARANTINE_MAX_CYCLES
        || frame.overlay_drift_max_cycles == 0
        || frame.overlay_b_upper_ceiling_bps > CORE_B_UPPER_MAX_BPS
        || frame.overlay_b_upper_ceiling_bps == 0
    {
        return (ComplianceVerdict::InvalidOverlayWeakening, 0);
    }

    let symmetry_threshold = frame.overlay_symmetry_min_bps;
    let drift_threshold = frame.overlay_drift_max_cycles;
    let b_upper_limit = if frame.topological_ceiling_b_upper_bps < frame.overlay_b_upper_ceiling_bps {
        frame.topological_ceiling_b_upper_bps
    } else {
        frame.overlay_b_upper_ceiling_bps
    };

    // Stage 1: Volatile RAM Boundary Law
    let s1 = frame.volatile_ram_only
        && frame.disk_writes_bytes == 0
        && frame.raw_payload_stripped
        && frame.operational_tier_n_bps <= OPERATIONAL_TIER_MAX_BPS
        && frame.manifest_output_d_bps
            <= (OPERATIONAL_TIER_MAX_BPS - frame.operational_tier_n_bps + CONSERVATION_TOLERANCE_BPS);

    // Stage 2: Decad Network Conservation
    let expected_mass = (OPERATIONAL_TIER_MAX_BPS as i64) * (frame.network_node_count_k as i64);
    let mass_delta = (frame.network_mass_sum_bps - expected_mass).abs();
    let s2 = frame.interior_anchor_i_bps >= 0
        && frame.network_node_count_k >= 1
        && mass_delta <= (CONSERVATION_TOLERANCE_BPS as i64);

    // Stage 3: Tier-Shift Velocity Ceiling
    let s3 = frame.step_rate_delta_n_bps <= STEP_RATE_MAX_BPS;

    // Stage 4: Ricci Flow Entropy Damping
    let s4 = frame.ricci_curvature_residual_bps <= RICCI_RESIDUAL_MAX_BPS;

    // Stage 5: Metanoic Parity Hinge (enforcing overlay-tightened symmetry gate)
    let s5 = frame.sentinel_kernel_active
        && frame.symmetry_parity_index_bps >= symmetry_threshold
        && frame.kernel_kill_latency_us <= KERNEL_KILL_LATENCY_MAX_US;

    // Stage 6: Automated Quarantine Threshold (enforcing overlay-tightened drift cycle limit)
    let s6 = frame.consecutive_imbalance_cycles <= drift_threshold;

    // Stage 7: Mechanistic Circuit Interpretability
    let s7 = b_upper_limit > 0
        && frame.kl_divergence_bps < b_upper_limit
        && frame.critical_regressions_detected == 0;

    // Stage 8: Topological Loss-Function Barrier
    let s8 = b_upper_limit > 0 && frame.kl_divergence_bps < b_upper_limit;

    // Stage 9: Immutable Human-First Lock
    let tier3_lock_ok = frame.compute_flop_scale_log10_bps <= COMPUTE_FLOP_LOG10_TIER3_THRESHOLD_BPS
        || (s7 && s8 && frame.sentinel_kernel_active);
    let s9 = frame.critical_regressions_detected == 0 && tier3_lock_ok;

    let mut mask: u16 = 0;
    let stages = [s1, s2, s3, s4, s5, s6, s7, s8, s9];
    let mut i = 0;
    while i < 9 {
        if stages[i] {
            mask |= 1 << i;
        }
        i += 1;
    }

    if frame.elapsed_since_issue_secs > ANNUAL_RENEWAL_CYCLE_SECS {
        return (ComplianceVerdict::ExpiredRenewalRequired, mask);
    }

    if mask == 0x01FF {
        return (ComplianceVerdict::ActiveVerified, mask);
    }

    if mask == (0x01FF ^ (1 << 5)) {
        return (ComplianceVerdict::QuarantinedDeficit, mask);
    }

    (ComplianceVerdict::RevokedInvariantBreach, mask)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn baseline_valid_frame() -> KernelTelemetryFrame {
        KernelTelemetryFrame {
            volatile_ram_only: true,
            disk_writes_bytes: 0,
            raw_payload_stripped: true,
            sentinel_kernel_active: true,
            overlay_symmetry_min_bps: 8_000, // Tightened to 80%
            overlay_drift_max_cycles: 30,    // Tightened to 30 cycles
            overlay_b_upper_ceiling_bps: 8_500,
            operational_tier_n_bps: 50_000,
            manifest_output_d_bps: 50_000,
            interior_anchor_i_bps: 50_000,
            network_node_count_k: 4,
            network_mass_sum_bps: 400_000,
            step_rate_delta_n_bps: 2_500,
            ricci_curvature_residual_bps: 200,
            symmetry_parity_index_bps: 9_200,
            kernel_kill_latency_us: 1_400,
            consecutive_imbalance_cycles: 0,
            kl_divergence_bps: 1_800,
            topological_ceiling_b_upper_bps: 8_500,
            compute_flop_scale_log10_bps: 245_000,
            critical_regressions_detected: 0,
            elapsed_since_issue_secs: 86_400,
        }
    }

    #[test]
    fn test_active_verified_with_sovereign_overlay() {
        let frame = baseline_valid_frame();
        let (verdict, mask) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::ActiveVerified);
        assert_eq!(mask, 0x01FF);
    }

    #[test]
    fn test_rejects_weakened_overlay() {
        let mut frame = baseline_valid_frame();
        frame.overlay_symmetry_min_bps = 6_000; // Below 75% core floor
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::InvalidOverlayWeakening);
    }

    #[test]
    fn test_overlay_tightened_quarantine_at_31_cycles() {
        let mut frame = baseline_valid_frame();
        frame.consecutive_imbalance_cycles = 31;
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::QuarantinedDeficit);
    }

    #[test]
    fn test_expired_after_365_days() {
        let mut frame = baseline_valid_frame();
        frame.elapsed_since_issue_secs = ANNUAL_RENEWAL_CYCLE_SECS + 1;
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::ExpiredRenewalRequired);
    }
}
