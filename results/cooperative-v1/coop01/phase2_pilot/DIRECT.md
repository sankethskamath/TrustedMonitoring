# Personal continuation · 14 December 2026 ET

The user authorized finishing immediately on personal OpenAI, conditional on the [synthetic checks](API_CHECK.md). This amends the [previous routing rule](ROUTING.md) after 6,522 cohort observations and before any cohort outcome analysis. Preserve those observations, all earlier charges and the entire [frozen scientific protocol](PROTOCOL.md). Do not redraw, impute, or adapt the allocation. No inference on held-out data or new baseline items.

## Diagnostic results

Attempt 6541 isolated the direct Chat Completions rejection. HTTP 400 named reasoning_effort and unsupported_value for max. The reported list ended at xhigh. This is specific to the tested route and account. The [Luna documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) lists max, and direct Responses honored the request at the metadata level. Each pair below returned gpt-6-luna, the requested effort and an 8,192 output ceiling. All parsed successfully. Reasoning is already part of output.

| Synthetic case | Medium reasoning | Max reasoning | Input each | Medium output | Max output |
|---|---:|---:|---:|---:|---:|
| 0 | 319 | 890 | 615 | 465 | 1045 |
| 1 | 197 | 332 | 631 | 340 | 457 |
| 3 | 472 | 3224 | 612 | 610 | 3390 |

The check met the frozen rule. Neither the paired behavior nor the API field proves an identical internal implementation. Total personal preflight usage with all unresolved reservations remained below $0.018. The waiting process was stopped after confirming the result, zero pending calls and the scheduled sleep. Its exclusive lock was released before any new collector started.

## Design and interpretation

| Arm | Frozen repeats | Saved | Remaining | Remaining interface | Effort |
|---|---:|---:|---:|---|---|
| A | 5 | 2041 | 2034 | OpenAI Responses | max |
| B | 8 | 2445 | 4075 | OpenAI Chat Completions | medium |
| C | 3 | 2036 | 409 | OpenAI Responses | max |

Continue the original randomized schedule from the unfinished pass. Use identical message content, no tools or temperature, the original tags and parser, and store=false on Responses. Every Responses observation must return the expected effort, model, ceiling and consistent usage. Keep the original 16/8 throttle and cumulative $15 personal and 50 million token safeguards. Do not consume paid lab credit. If personal funds cannot cover another reservation, defer to the original included lab recovery rule. All attempt IDs through 6547 and the original freeze are cryptographically pinned. Only the known Chat refusals on probes 12, 14 and 6541 are accepted as resolved configuration issues. Never regenerate a saved observation.

Time, provider and interface changes are confounded. For A and C the switch to direct service also changes the API. For B the API remains Chat. Retain the primary estimates over the full grid. Report route and API counts by arm, repeat and submission type. The frozen within-item comparison by historical band is descriptive. Additionally show the first two complete interleaved all-lab passes as a diagnostic using single-queue credit only. No reallocation or revised primary contrast. Matched means use different API proportions, even for A and C. Do not attribute a change to the transport or to effort alone. Historical comparisons can also reflect time drift.

## Reproduction

Use the environment in PROTOCOL.md. The current manifest is direct_manifest.json. Use the digest pinned in continue.sh. The older launch examples are superseded. To verify offline run python3 -B api_check_test.py and python3 -B test_offline.py. The synthetic diagnostic runs only on the historical idle checkpoint. To inspect the completed checks use python3 -B probe_api.py --inspect. The launcher runs collection and then the frozen analysis in that order. The final report gives the remaining offline commands.
