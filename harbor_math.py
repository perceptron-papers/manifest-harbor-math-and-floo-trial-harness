"""Recompute Manifest/Harbor's launch numbers. All inputs are company or
investor claims from Dec 15, 2026, plus Harbor Hub list pricing checked
Dec 16, 2026. Nothing here is independently audited."""
import json

TOKENS_PER_WEEK = 600e12        # "more than 600T tokens a week" (a16z, Dec 15)
SPEND_PER_WEEK = 400e6          # "$400M in token spend a week" (a16z, Dec 15)
SEED = 60e6                     # $60M seed (Manifest announcement, Dec 15)
HUB_FEE = 0.08                  # Harbor-billed inference: cost + 8% (pricing page)
CPU_CORE_HOUR = 0.1561032       # Harbor Hub sandbox, per physical core-hour
GIB_HOUR = 0.0264132            # Harbor Hub sandbox, per GiB-hour

out = {}
out["implied_blended_usd_per_million_tokens"] = SPEND_PER_WEEK / (TOKENS_PER_WEEK / 1e6)
out["annualized_tokens"] = TOKENS_PER_WEEK * 52
out["annualized_spend_usd"] = SPEND_PER_WEEK * 52
out["seed_as_share_of_one_week_spend"] = SEED / SPEND_PER_WEEK
out["seed_in_days_of_claimed_spend"] = SEED / SPEND_PER_WEEK * 7
# If a share of the claimed flow were billed through Hub credits at +8%.
# BYOK inference carries no Harbor fee, so this is a capture scenario, not a forecast.
for share in (0.001, 0.01, 0.05, 0.10):
    out[f"hub_fee_at_{share:.1%}_capture_usd_per_year"] = SPEND_PER_WEEK * 52 * share * HUB_FEE
# Sandbox unit economics at list price.
out["sandbox_1core_4gib_usd_per_hour"] = CPU_CORE_HOUR + 4 * GIB_HOUR
out["sandbox_1core_4gib_usd_per_minute"] = (CPU_CORE_HOUR + 4 * GIB_HOUR) / 60
out["developer_50usd_credits_core_hours_1core_4gib"] = 50 / (CPU_CORE_HOUR + 4 * GIB_HOUR)
out["team_10000_concurrent_trials_1h_sandbox_usd"] = 10000 * (CPU_CORE_HOUR + 4 * GIB_HOUR)
# A 10-minute trial: sandbox vs inference at the implied blended rate.
# 200k tokens is a labeled assumption for a mid-length coding-agent trial.
out["trial_10min_sandbox_usd"] = (CPU_CORE_HOUR + 4 * GIB_HOUR) / 6
out["trial_200k_tokens_at_blended_usd"] = 0.2 * out["implied_blended_usd_per_million_tokens"]
out["trial_200k_tokens_hub_fee_usd"] = out["trial_200k_tokens_at_blended_usd"] * HUB_FEE

if __name__ == "__main__":
    print(json.dumps(out, indent=2))
