## ADDED Requirements

### Requirement: Live-server sustained DFlash2 acceptance sweep
`qualify/dflash2_long_context.py` SHALL accept `--base-url` to measure an already-running Flare HTTP endpoint without starting or stopping a container (refusing an unhealthy URL before sending requests), and SHALL accept optional comma-separated `--lengths` (sent longest length first) while preserving the existing two-bucket `(past_native_tokens, sub_native_tokens)` container behavior and summary schema when `--lengths` is omitted. On `--base-url` runs, the probe SHALL wait for zero active, pending, and in-flight HTTP requests before and after each request and SHALL record per bucket whether the `/metrics` delta reflects exactly one admitted and one completed request with zero failed requests (`isolated`), along with `cached_tokens`, `multimodal_tokens`, and `rounds_by_shape`.

#### Scenario: Unhealthy live server is refused
- **WHEN** `qualify/dflash2_long_context.py` runs with `--base-url http://127.0.0.1:8100` and `/health` is not HTTP 200
- **THEN** the probe exits non-zero before sending any completion request and starts no Docker container

#### Scenario: Multi-length sweep runs longest first and isolates metrics
- **WHEN** `qualify/dflash2_long_context.py` runs with `--base-url http://127.0.0.1:8100 --model-id Qwen3.6 --lengths 10000,200000,320000,500000`
- **THEN** requests are sent in descending length order (`500000`, `320000`, `200000`, `10000`), each bucket records `prompt_tokens`, `cached_tokens`, `accepted_per_round`, `acceptance_rate`, `rounds_by_shape`, and `isolated`, and `summary.json` evaluates the past-native acceptance ratio against the longest sub-native baseline

#### Scenario: Two-bucket container default is unchanged
- **WHEN** `qualify/dflash2_long_context.py` runs without `--base-url` and without `--lengths`
- **THEN** it starts and stops one container via `dflash2_served.container_command` and writes the existing `past_native` / `sub_native` / `ratio` / `criterion_met` summary unchanged

### Requirement: Multimodal past-262k M-RoPE DFlash2 probe
`qualify/dflash2_long_context.py` SHALL accept `--prepend-image` to prepend a deterministic `448x448` two-half synthetic PNG (`data:image/png;base64,...`, left red and right blue, encoded using Python standard-library modules only) to the catalog user message and ask for both image region colors alongside the three catalog records. A multimodal run SHALL require word-boundary visual color grounding for both halves, catalog retrieval, and reported `multimodal_tokens.image` of at least 4 (ensuring non-zero Qwen M-RoPE `rope_delta`) on every bucket, and SHALL require `prompt_tokens - image_tokens` to exceed 262,144 on past-native buckets (with at least one past-native bucket present).

#### Scenario: Multimodal prompt exercises non-zero M-RoPE offset past 262k
- **WHEN** `qualify/dflash2_long_context.py` builds a request with `--prepend-image` at 320,000 target tokens
- **THEN** the catalog user message contains an `image_url` part with a valid `448x448` PNG data URI followed by the `_catalog` text part, and the question asks for both image colors and the three service records

#### Scenario: Multimodal pass criterion enforces image tokens and visual grounding
- **WHEN** a multimodal response retrieves all three service records and names both `red` and `blue` with `multimodal_tokens.image == 196` and `prompt_tokens == 319848`
- **THEN** the bucket records `visual_check.passed == true` and `prompt_tokens - image_tokens > 262144`; missing either color or reporting fewer than 4 image tokens fails the check
