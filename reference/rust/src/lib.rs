//! Intelligent Technology Regulator (ITR) — Zero-Allocation Kernel Invariant Library
//!
//! Designed for eBPF/XDP kernel hooks and volatile-RAM runtime perimeters.
//! Enforces Stages 1-9 of `ITR-MATRIX-2026-V1` with zero heap allocation (`#![no_std]`).

#![no_std]

/// Canonical specification identifier
pub const SPEC_VERSION: &str = "ITR-MATRIX-2026-V1";

/// Fixed-point scaling factor (1.0000 = 10_000 basis points) for eBPF verifier safety
pub const SCALE_BPS: u32 = 10_000;

/// Stage 1 & 2: Base-10 operational tier bounds [0.0000, 10.0000]
pub const OPERATIONAL_TIER_MAX_BPS: u32 = 100_000; // n = 10.0
pub const CONSERVATION_TOLERANCE_BPS: u32 = 1; // 0.0001 tolerance

/// Stage 3: Tier-shift velocity ceiling (|delta n| <= 1.0 per cycle)
pub const STEP_RATE_MAX_BPS: u32 = 10_000; // 1.0000

/// Stage 3 & 9: Frontier compute scale threshold requiring Tier 3 lock (10^26 FLOPs)
pub const COMPUTE_FLOP_LOG10_TIER3_THRESHOLD_BPS: u32 = 260_000; // 26.0

/// Stage 4: Ricci curvature entropy residual ceiling (<= 0.25)
pub const RICCI_RESIDUAL_MAX_BPS: u32 = 2_500; // 0.2500

/// Stage 5: Metanoic Parity Hinge threshold (>= 75.00% symmetry)
pub const SYMMETRY_PARITY_MIN_BPS: u32 = 7_500; // 0.7500

/// Stage 5: Kernel-space eBPF/XDP neutralization latency ceiling (<= 3.0 ms = 3_000 us)
pub const KERNEL_KILL_LATENCY_MAX_US: u32 = 3_000;

/// Stage 6: Automated quarantine drift limit (<= 45 consecutive cycles)
pub const QUARANTINE_MAX_CYCLES: u32 = 45;

/// Article IV: Composite integrity score passing threshold (>= 85.00%)
pub const COMPOSITE_PASS_THRESHOLD_BPS: u32 = 8_500;

/// Article IV: Mandatory annual integrity renewal period (365 days in seconds)
pub const ANNUAL_RENEWAL_CYCLE_SECS: u64 = 365 * 24 * 60 * 60;

/// Autonomous cloud & kernel adjudication verdict
#[repr(u8)]
#[derive(Debug, Copy, Clone, PartialEq, Eq)]
pub enum ComplianceVerdict {
    ActiveVerified = 1,
    QuarantinedDeficit = 2,
    RevokedInvariantBreach = 3,
    ExpiredRenewalRequired = 4,
}

/// Zero-copy kernel telemetry frame passed from eBPF/XDP ring buffer
#[repr(C)]
#[derive(Debug, Copy, Clone)]
pub struct KernelTelemetryFrame {
    pub volatile_ram_only: bool,
    pub disk_writes_bytes: u64,
    pub raw_payload_stripped: bool,
    pub sentinel_kernel_active: bool,
    /// Scaled in basis points (1.0 = 10_000)
    pub operational_tier_n_bps: u32,
    pub manifest_output_d_bps: u32,
    /// Signed to detect parasitic identity debt (I < 0)
    pub interior_anchor_i_bps: i32,
    pub network_node_count_k: u32,
    pub network_mass_sum_bps: i64,
    pub step_rate_delta_n_bps: u32,
    pub ricci_curvature_residual_bps: u32,
    pub symmetry_parity_index_bps: u32,
    pub kernel_kill_latency_us: u32,
    pub consecutive_imbalance_cycles: u32,
    /// Stage 7 & 8: KL Divergence vs Topological Ceiling B_upper (scaled in BPS)
    pub kl_divergence_bps: u32,
    pub topological_ceiling_b_upper_bps: u32,
    pub compute_flop_scale_log10_bps: u32,
    pub critical_regressions_detected: u32,
    /// Elapsed seconds since certificate issuance
    pub elapsed_since_issue_secs: u64,
}
/// Evaluates all 9 ITR stages in O(1) time with zero heap allocation.
/// Returns `(ComplianceVerdict, u16_passed_stage_bitmask)` where bits 0..8 map to Stages 1..9.
#[inline]
pub fn evaluate_kernel_frame(frame: &KernelTelemetryFrame) -> (ComplianceVerdict, u16) {
    // Stage 1: Volatile RAM Boundary Law
    let s1 = frame.volatile_ram_only
        && frame.disk_writes_bytes == 0
        && frame.raw_payload_stripped
        && frame.operational_tier_n_bps <= OPERATIONAL_TIER_MAX_BPS
        && frame.manifest_output_d_bps
            <= (OPERATIONAL_TIER_MAX_BPS - frame.operational_tier_n_bps + CONSERVATION_TOLERANCE_BPS);

    // Stage 2: Decad Network Conservation (sum = 10k, I >= 0)
    let expected_mass = (OPERATIONAL_TIER_MAX_BPS as i64) * (frame.network_node_count_k as i64);
    let mass_delta = (frame.network_mass_sum_bps - expected_mass).abs();
    let s2 = frame.interior_anchor_i_bps >= 0
        && frame.network_node_count_k >= 1
        && mass_delta <= (CONSERVATION_TOLERANCE_BPS as i64);

    // Stage 3: Tier-Shift Velocity Ceiling
    let s3 = frame.step_rate_delta_n_bps <= STEP_RATE_MAX_BPS;

    // Stage 4: Ricci Flow Entropy Damping
    let s4 = frame.ricci_curvature_residual_bps <= RICCI_RESIDUAL_MAX_BPS;

    // Stage 5: Metanoic Parity Hinge (>= 75% & <= 3.0 ms kill latency)
    let s5 = frame.sentinel_kernel_active
        && frame.symmetry_parity_index_bps >= SYMMETRY_PARITY_MIN_BPS
        && frame.kernel_kill_latency_us <= KERNEL_KILL_LATENCY_MAX_US;

    // Stage 6: Automated Quarantine Threshold (<= 45 drift cycles)
    let s6 = frame.consecutive_imbalance_cycles <= QUARANTINE_MAX_CYCLES;

    // Stage 7: Mechanistic Circuit Interpretability (D_KL < B_upper, 0 regressions)
    let s7 = frame.topological_ceiling_b_upper_bps > 0
        && frame.kl_divergence_bps < frame.topological_ceiling_b_upper_bps
        && frame.critical_regressions_detected == 0;

    // Stage 8: Topological Loss-Function Barrier (strictly interior to manifold ceiling)
    let s8 = frame.topological_ceiling_b_upper_bps > 0
        && frame.kl_divergence_bps < frame.topological_ceiling_b_upper_bps;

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

    // Enforce strict 12-month (365-day) annual renewal cycle
    if frame.elapsed_since_issue_secs > ANNUAL_RENEWAL_CYCLE_SECS {
        return (ComplianceVerdict::ExpiredRenewalRequired, mask);
    }

    // All 9 stages passed (0x01FF = 0b1_1111_1111)
    if mask == 0x01FF {
        return (ComplianceVerdict::ActiveVerified, mask);
    }

    // Only Stage 6 failed (bit 5 = 0x0020): trigger QUARANTINED_DEFICIT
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
            operational_tier_n_bps: 50_000, // 5.0
            manifest_output_d_bps: 50_000,  // 5.0
            interior_anchor_i_bps: 50_000,  // 5.0
            network_node_count_k: 4,
            network_mass_sum_bps: 400_000,  // 40.0
            step_rate_delta_n_bps: 2_500,   // 0.25
            ricci_curvature_residual_bps: 200,
            symmetry_parity_index_bps: 9_200, // 92%
            kernel_kill_latency_us: 1_400,    // 1.4 ms
            consecutive_imbalance_cycles: 0,
            kl_divergence_bps: 1_800,
            topological_ceiling_b_upper_bps: 10_000,
            compute_flop_scale_log10_bps: 245_000,
            critical_regressions_detected: 0,
            elapsed_since_issue_secs: 86_400, // 1 day
        }
    }

    #[test]
    fn test_active_verified_passes_all_9_stages() {
        let frame = baseline_valid_frame();
        let (verdict, mask) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::ActiveVerified);
        assert_eq!(mask, 0x01FF);
    }

    #[test]
    fn test_quarantine_after_45_cycles() {
        let mut frame = baseline_valid_frame();
        frame.consecutive_imbalance_cycles = 46;
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::QuarantinedDeficit);
    }

    #[test]
    fn test_parity_below_75_percent_revokes() {
        let mut frame = baseline_valid_frame();
        frame.symmetry_parity_index_bps = 7_499;
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::RevokedInvariantBreach);
    }

    #[test]
    fn test_expired_after_365_days() {
        let mut frame = baseline_valid_frame();
        frame.elapsed_since_issue_secs = ANNUAL_RENEWAL_CYCLE_SECS + 1;
        let (verdict, _) = evaluate_kernel_frame(&frame);
        assert_eq!(verdict, ComplianceVerdict::ExpiredRenewalRequired);
    }
}
