"""Same-world comparison: current Agentus vs an experimental higher-capability profile.

The world configuration and seeds are identical between arms. The Plus arm
changes only declared behavioural constants in the interaction model. No
production source files are edited; the overrides exist only in this process.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import hrm_genesis.human.interactions as interactions
from experiments.genesis.run_agentus_capacity_multiseed import (
    SEEDS,
    compact_summary,
    run,
)

PLUS_PROFILE = {
    # More room to retain witnessed events, especially useful demonstrations.
    "WITNESSED_MEMORY": 128,
    # More opportunities to manipulate/test physical affordances each day.
    "MAX_INTERACTIONS_PER_TICK": 6,
    # Faster appraisal of observed consequences.
    "OBSERVATION_RATE": 0.75,
    # More frequent attempts to reproduce a witnessed, consequential action.
    "IMITATION_PER_CONSEQUENCE": 0.30,
    "IMITATION_CAP": 0.85,
    # More independent exploration, so agents do not rely only on imitation.
    "EXPLORE_HUNGRY": 0.40,
    "EXPLORE_SATED": 0.12,
}


def apply_profile(profile: dict[str, float | int]) -> None:
    for name, value in profile.items():
        setattr(interactions, name, value)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--seed-count", type=int, default=4)
    parser.add_argument("--out", default="agentus_plus_comparison.json")
    args = parser.parse_args()

    if args.days < 1:
        parser.error("--days must be positive")
    if not 1 <= args.seed_count <= len(SEEDS):
        parser.error(f"--seed-count must be between 1 and {len(SEEDS)}")

    selected_seeds = SEEDS[: args.seed_count]
    results = []

    for seed in selected_seeds:
        # Baseline uses the repository's current defaults.
        baseline = run(seed, "v1", args.days)
        baseline["experiment_arm"] = "current_v1"
        baseline["behavior_parameters"] = "repository defaults"
        results.append(baseline)
        print("AGENTUS_PLUS_RESULT:", json.dumps({
            "arm": "current_v1",
            **compact_summary(baseline),
        }, sort_keys=True), flush=True)

        # Fresh simulation, same seed/world, with process-local overrides.
        apply_profile(PLUS_PROFILE)
        boosted = run(seed, "v1", args.days)
        boosted["experiment_arm"] = "agentus_plus"
        boosted["behavior_parameters"] = PLUS_PROFILE
        results.append(boosted)
        print("AGENTUS_PLUS_RESULT:", json.dumps({
            "arm": "agentus_plus",
            **compact_summary(boosted),
        }, sort_keys=True), flush=True)

    payload = {
        "experiment": "same-world Agentus capability comparison",
        "days": args.days,
        "seeds": selected_seeds,
        "world": {
            "width": 16,
            "height": 16,
            "ticks_per_year": 365,
            "ecology": "current v1 capacity runner configuration",
        },
        "plus_profile": PLUS_PROFILE,
        "results": results,
    }
    Path(args.out).write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    print(f"WROTE_RESULTS: {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
