# long-context-passkey-retrieval Specification

## Purpose
Measure whether a served Qwen3.8-Flash-Next package retrieves a passkey placed at a chosen depth of a prompt, below and beyond the native 262,144-token context, so a rope-scaled package's long-context quality is recorded per package against the native package.

## Requirements


### Requirement: Passkey prompt construction

`qualify/long_context_passkey.py` SHALL build a chat request whose user message is the frozen workload's service catalog sized by `dflash2_long_context.records_for` to a target prompt-token count at a tokens-per-record rate (`--tokens-per-record`, default the Qwen-calibrated `TOKENS_PER_RECORD`), with one passkey sentence `The pass key is <passkey>. Remember it. <passkey> is the pass key.` inserted between catalog lines at `round(depth × records)`, followed by the question `What is the pass key? The pass key is`; the request SHALL carry the workload's sampling fields with `top_k=1`, `max_tokens` from `--max-tokens` (default 32), `chat_template_kwargs` from `--template-kwargs` (default `{"enable_thinking": false}`) merged over `add_generation_prompt: true`, a seed, and no token-id or timestamp echo, and the passkey SHALL be a five-digit string drawn per cell from a seeded generator that does not occur in the catalog text.

#### Scenario: Needle at depth

- **WHEN** `prompt(records=4800, depth=0.5, passkey="48213", model="ckpt")` is built with the defaults
- **THEN** the catalog lines before and after the inserted sentence are exactly `_catalog(4800)` split at line 2400, the last message asks for the pass key, `top_k` is 1, `max_tokens` is 32, `chat_template_kwargs` is `{"enable_thinking": false, "add_generation_prompt": true}`, and `return_token_ids` is false

#### Scenario: Reasoning template arm

- **WHEN** the probe runs with `--template-kwargs '{"reasoning_strength": "low"}' --max-tokens 256`
- **THEN** every cell's request carries `chat_template_kwargs` `{"reasoning_strength": "low", "add_generation_prompt": true}` and `max_tokens` 256, and the pass criterion is unchanged: the reply's content contains the passkey

#### Scenario: Tokenizer-calibrated sizing

- **WHEN** the probe runs with `--tokens-per-record 56.54 --lengths 1000000`
- **THEN** the cell's catalog has `round(1000000 / 56.54)` records

#### Scenario: Passkey absent from filler

- **WHEN** a passkey is drawn for any cell
- **THEN** the five-digit string does not occur in `_catalog(records)` for that cell's record count

### Requirement: Pass criterion and grid

A cell SHALL pass when the reply's content contains the cell's passkey; `summary.json` SHALL record per cell the prompt-token count, passkey, reply, `passed`, request seconds, and accepted drafts per round from the metrics delta, plus a `grid` of pass/fail keyed by target length then depth and an `all_passed` flag; the probe's exit status SHALL be 0 only when every cell passed.

#### Scenario: Reply carries the passkey

- **WHEN** the reply content is `48213.` for passkey `48213`
- **THEN** the cell passes

#### Scenario: Reply misses the passkey

- **WHEN** the reply content is `I do not know` or carries a different five-digit string
- **THEN** the cell fails, `all_passed` is false, and the probe exits 1

### Requirement: Serving order and packages

The probe SHALL serve one package per run through `dflash2_served.container_command` with history drafts off and the requested `--max-context-tokens`, or with `--base-url` measure an instance served elsewhere (the console's) that it neither starts nor stops, refusing an unhealthy URL before any cell; it SHALL send cells longest length first, depths in ascending order within a length, so no cell's prompt is a prefix of an earlier one; a run against a native-context package SHALL take only lengths below that package's native context, and a run against a package whose declared context exceeds its checkpoint's native context (the rope-scaled Qwen yarn4 packages, the 1048576-token Muse Glimmer package) SHALL include at least one length below the native context as the baseline row.

#### Scenario: Longest first

- **WHEN** the lengths are 200000, 320000, 520000, 1000000 and the depths 0.1, 0.5, 0.9
- **THEN** the first request is the 1,000,000-token cell at depth 0.1 and the last is the 200,000-token cell at depth 0.9, and the serving container is started once

#### Scenario: Native baseline

- **WHEN** the native MTP package is run with `--lengths 200000 --max-context-tokens 262144`
- **THEN** three cells run and the summary's grid has the single length key `200000`

#### Scenario: Muse Glimmer arm

- **WHEN** the console serves the 1048576-token Muse Glimmer package and the probe runs with `--base-url http://127.0.0.1:8100 --lengths 100000,200000,320000,520000,1000000 --tokens-per-record 56.54 --template-kwargs '{"reasoning_strength": "low"}' --max-tokens 256`
- **THEN** no container is started or stopped, fifteen cells run longest first, each records `prompt_tokens`, `passed`, `request_seconds` and `accepted_per_round`, the 100000 row is the below-native baseline, and `summary.json` lands under `qualify/results/glimmer-passkey/`

### Requirement: Variable-tracking task

`qualify/long_context_passkey.py` SHALL accept `--task tracking` (default `passkey`, whose behaviour is unchanged) and in that task SHALL insert, between catalog lines, a chain of assignment sentences whose first assigns a five-digit value to a variable and whose later ones each assign the previous variable to a new one, spread evenly through the prompt in chain order starting at the cell's depth; the question SHALL ask for the value of the last variable, and a cell SHALL pass when the reply's content contains the first value. The task follows RULER's multi-hop variable tracking.

#### Scenario: Chain construction

- **WHEN** a tracking cell is built with four hops at depth 0.1
- **THEN** the prompt holds one sentence assigning a five-digit value and three sentences each assigning the previous variable, in chain order, and the question names the last variable

#### Scenario: Passkey default unchanged

- **WHEN** the probe runs without `--task`
- **THEN** every request equals the request the probe built before this change

#### Scenario: Tracking pass criterion

- **WHEN** the reply to a tracking cell contains the chain's first value
- **THEN** the cell passes, and a reply naming a variable or a different number fails

### Requirement: Scaled against native comparison below the native context

A comparison of a rope-scaled package with the native package SHALL run both tasks at 8,000, 64,000 and 200,000 tokens on each package with the same seeds, and its record SHALL hold each package's grid plus, per cell, whether the two replies are identical.

#### Scenario: Paired cells

- **WHEN** both summaries for the same task and seed are compared
- **THEN** the comparison lists eighteen cell pairs, each with both `passed` values and a `replies_identical` flag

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
