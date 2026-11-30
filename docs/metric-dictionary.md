# CS2 metric dictionary v0 — provisional research definitions

No metric here is verified as a PrizePicks settlement definition. All current parsed
outputs are quarantined. Preserve provider box scores and raw events separately.

| Metric/unit | Scope/eligible events | Exclusions/formula | Source and reconciliation/limits |
|---|---|---|---|
| candidate_enemy_kills / count | Single map; resolved opposing-side death events in non-knife rounds between freeze end and round end inclusive | Count attacker events; exclude warmup, post-round, suicide, team kill, zero IDs and non-playing sides | Awpy kills + rounds; must compare to independent map box score. Post-round semantics provisional; do not silently align a mismatch |
| candidate_headshot_kills / count | Same eligible events with headshot flag | Sum flags, not headshot percentage | Compare independent headshot counts with matching scope; unresolved flags fail aggregation |
| recorded assists / count | Single recorded assister on a death event | Future aggregate needs resolved teammate identity, no self/victim credit, eligible-round rules | Raw kills table preserved. Not aggregated or enabled yet |
| parser assists / count | Awpy stats definition | Includes recorded and additional flash-assisted contributors; several players may get credit | Store under parser stats only; cannot substitute for recorded assists |
| flash assistance / count | Parser-specific blind participation | Keep separate from recorded assists; identify union/overlap explicitly | Requires flash-state and official definition validation; not enabled |
| deaths / count | Player deaths within verified competition scope | World/suicide handling requires source definition | Parser stats retained unverified; not an official counter |
| rounds / count | Completed regulation and overtime rounds | Knife rounds excluded for candidates; boundaries nonoverlapping | Round table retains parser fields; do not equate side wins with team wins across halftime |
| damage / health points | Raw player_hurt events | Future ADR must cap overkill correctly; raw dmg_health sum is not ADR | Raw damage retained; no independent ADR reconstruction yet |
| opening duel / count | First qualifying enemy death per verified round | Tie ordering/source event index must be preserved | Future feature; no production implementation |

Canonical identities will use source SteamID plus explicit provider aliases, never
display names alone. Substitutions, technical restarts, multipart demos, missing
rounds, and patch changes require validation. Only single-file demos are supported
by this pilot. No MR15 records are merged into CS2 MR12. An observed event count is
not a calibrated forecast or verified settlement total.
