<div align="center">

<img src="assets/roboquiz-banner.svg" alt="RoboQuiz-Judge" width="100%">

[![React Native](https://img.shields.io/badge/React_Native-20232A?logo=react&logoColor=61DAFB)](https://reactnative.dev/)
[![Expo](https://img.shields.io/badge/Expo-111827?logo=expo&logoColor=white)](https://expo.dev/)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-4338CA)](https://openrouter.ai/)
![Version](https://img.shields.io/badge/version-3.0.0-047857)
![Benchmark](https://img.shields.io/badge/benchmark-300%20slots%20%2B%2090%20controls-2563eb)

Cross-LLM question generation, analytical validation and reproducible computational assessment for robotics education.

[Overview](#-overview) · [Architecture](#-architecture) · [Results](#-experimental-results) · [Quick start](#-quick-start) · [Artifacts](#-research-artifacts)

</div>

## 🤖 Overview

RoboQuiz-Judge is a mobile/web research prototype for on-demand multiple-choice quizzes. One LLM generates a question and key; a different LLM independently solves and evaluates the question. A deterministic gate combines key agreement, uniqueness, ambiguity detection and five quality criteria.

- **Quiz Mode:** ten questions at a selected difficulty, with five alternatives, answer feedback and explanations.
- **Benchmark Mode:** 300 scheduled generated slots and 90 analytical control variants evaluated by both models.
- **Research instrumentation:** complete requests/responses, attempts, provider, latency, costs, tokens, verdicts and checkpoint/resume.
- **Configurable models:** Ling-3.0-flash and GPT-OSS-120B are retained in v3; alternative pairs can be evaluated in future runs.

<img src="assets/interface-modes.svg" alt="Quiz and benchmark interface schematic" width="100%">

## 🧠 Architecture

```mermaid
flowchart TD
    A["Topic + difficulty"] --> B["Generator LLM"]
    B --> C{"Valid schema?"}
    C -->|No| F["Bounded retry / abstain"]
    C -->|Yes| D["Independent judge LLM"]
    Q["Analytical controls: expected answer sets withheld"] --> D
    D --> E{"Valid judge response?"}
    E -->|No| F
    E -->|Yes| G{"All acceptance conditions satisfied?"}
    G -->|Yes| H["Accept"]
    G -->|No| I["Reject"]
    F --> J["Checkpoint and export"]
    H --> J
    I --> J
    H --> K["Quiz presentation"]
    J --> W["Offline wrong-key counterfactual"]
```

The judge receives the stem, alternatives, topic and requested difficulty, but not the original answer key, explanation or generator identity.

$$
A(q,z)=\mathbf{1}[S=\{k\}](1-b)\prod_{i=1}^{5}c_i
$$

Here $S$ is the judge's set of defensible answers, $k$ the proposed key, $b$ the ambiguity indicator, and $c_i$ the five criteria: scientific correctness, clarity, difficulty match, topic relevance and distractor quality. Invalid schema or exhausted processing attempts cause abstention rather than semantic approval.

## 🧪 Experimental protocol

| Parameter | Setting |
|---|---|
| Models | [Ling-3.0-flash](https://openrouter.ai/inclusionai/ling-3.0-flash), [GPT-OSS-120B](https://openrouter.ai/openai/gpt-oss-120b) |
| Main slots | 5 topics × 3 levels × 2 generators × 10 repetitions = 300 |
| Difficulty | Easy, Medium, Hard (100 slots per level) |
| Topics | Industrial, Mobile, Collaborative, Humanoid and Service Robotics |
| Temperature | 0.7 generation; 0 judgment |
| Output limit / timeout | 2,048 tokens / 90 seconds |
| Retries | At most two attempts per benchmark stage |
| Routing | OpenRouter default, actual provider recorded |
| Baselines | E1 Ling alone; E2 GPT-OSS alone |
| Cross-judge | E3 Ling → GPT-OSS; E4 GPT-OSS → Ling |
| Analytical controls | 30 numerical bases × 3 variants × 2 judges = 180 scheduled judgments |
| Counterfactual | 60 wrong-key tests using the existing clean judge responses, without new API requests |

Control templates: distance conversion, revolutions, reduction gearbox, travel distance, differential-drive yaw rate and static torque. Each base generates a single-answer, multiple-equivalent-answer and no-correct-answer variant. Options and execution order are shuffled using seed 31001. The earlier 30-slot run is retained separately as a pilot. Baselines reuse main generation objects.

## 📊 Experimental results

Run ID: `1796131343016-0lz2lwo` · December 1, 2026 · elapsed 6,086.558 s.

| Scheduled main slots | Valid generations | Valid judgments | Gate accepted |
| :---: | :---: | :---: | :---: |
| 300 | 264 | 251 | 238 |
| API attempts | Reported tokens | Main cost (USD) | Full cost (USD) |
| 844 | 1,033,266 | 0.0922467446 | 0.1237154272 |

Final yield: 79.33% (238/300). Exact key agreement: 95.62% (240/251 valid judgments). Full-gate acceptance among valid judgments: 94.82% (238/251).

<img src="assets/benchmark-outcomes.svg" alt="Main benchmark outcomes by difficulty" width="100%">

| Outcome | Ling → GPT-OSS | GPT-OSS → Ling |
|---|---:|---:|
| Scheduled | 150 | 150 |
| Valid generations | 114 | 150 |
| Valid judgments | 114 | 137 |
| Exact key agreement | 111 | 129 |
| Accepted | 109 | 129 |
| Semantic rejection | 5 | 8 |
| Terminal processing failure | 36 | 13 |

### 🔬 Analytical validation

| Variant | Valid judgments | Exact sets |
|---|---:|---:|
| Clean | 60/60 | 60/60 |
| Multiple correct | 59/60 | 53/59 |
| No correct answer | 48/60 | 48/48 |
| Total | 167/180 | 161/167 |

Conditional exact-set accuracy: 96.41%. Operational exact-set accuracy (including failed judgments in the denominator): 89.44%. The gate rejected 105/107 completed invalid control judgments (98.13%). Two multiple-answer controls were accepted; 13 invalid control judgments failed. All 60 wrong-key counterfactuals were rejected, including 41 genuine clean-to-corrupted decision flips; 19 clean versions were already rejected for difficulty. Clean-control exact answer solving (60/60) and full-gate acceptance (41/60) are distinct metrics.

<img src="assets/control-templates.svg" alt="Exact answer sets, mismatches and failures by template" width="100%">

### ⚡ Computational profile

<img src="assets/api-latency.svg" alt="API latency by role" width="100%">

<img src="assets/cost.svg" alt="Cost by pipeline" width="100%">

The main run used 646 API attempts; the control experiment used 198. In total, 162 attempts failed, including 144 length-terminated responses. All recorded calls reported token usage and cost. Provider routing and reasoning-token telemetry require caution when interpreting inference comparisons.

### 🎯 Diversity and key positions

<img src="assets/key-positions.svg" alt="Generated answer-key distribution by model" width="100%">

There were 22 repeated normalized stems, all among accepted items, giving 216 distinct accepted stems. No semantic deduplication or student-level difficulty calibration is asserted. The key-position imbalance motivates option randomization and key remapping.

### 📈 Descriptive uncertainty

| Metric | Estimate | Wilson 95% interval | Cluster-bootstrap 95% interval |
|---|---:|---:|---:|
| Main yield | 79.33% | 74.39–83.53% | 74.33–84.67% |
| Key agreement | 95.62% | 92.32–97.54% | 91.90–98.81% |
| Conditional control exact sets | 96.41% | 92.38–98.34% | 93.57–98.80% |
| Operational control exact sets | 89.44% | 84.10–93.14% | 85.56–93.33% |
| Invalid-control rejection (valid judgments) | 98.13% | 93.44–99.49% | 95.33–100% |

Cluster resampling uses ten matched repetitions or 30 analytical bases, with 20,000 draws and seed 31001. These are descriptive intervals for the observed design. Analytical ground truth applies to the constructed numerical controls, not all generated robotics content.

## 🚀 Quick start

1. Open [Expo Snack](https://snack.expo.dev/) and copy [RoboQuiz_App.js](RoboQuiz_App.js) into its `App.js`.
2. Add `expo-file-system` (compatible SDK including `/legacy`) and `expo-sharing`.
3. Configure your private [OpenRouter API key](https://openrouter.ai/keys) in `LING_API_KEY`. The second key can remain empty to reuse the first.
4. Run the web preview. Select Quiz Mode or **Open Benchmark → Run Full Benchmark (300 + controls)**.
5. Keep the same browser and origin for IndexedDB checkpoints; export all five files before deleting a run.

> [!WARNING]
> Never commit real API keys. Client-side keys are visible to users; use a server-side proxy for production. API usage may incur charges.

## 📁 Research artifacts

| File | Purpose |
|---|---|
| [Application v3](RoboQuiz_App.js) | Exact tested source |
| [Main results CSV](data/benchmark_v3/results.csv) | 600 condition rows reusing 300 slots |
| [API calls CSV](data/benchmark_v3/api_calls.csv) | 844 attempts |
| [Analytical controls CSV](data/benchmark_v3/controls.csv) | 180 scheduled judgments and counterfactual outcomes |
| [Human-review worksheet](data/benchmark_v3/human_review.csv) | 264 blinded items; human ratings not completed |
| [Raw JSON parts](data/benchmark_v3/raw_parts/) | Original complete JSON stored in five byte-verifiable contiguous segments |
| [Reconstruction script](scripts/reconstruct_json.py) | Recreates exact original JSON |
| [Analysis script](scripts/analyze.py) | Independent audit, intervals and regenerated plots |
| [Offline tests](scripts/test_core.cjs) | Synthetic tests, not experimental results |

The 12.1 MB raw JSON is stored in five ordered segments due to a single-transfer limit. Reconstruct it locally with the provided script. The resulting SHA-256 must equal `7648a696b6942544a6372e6320772576108ea28d388a0aab32f847aaa511ba27`. The original duplicate JSON export was byte-identical and is not counted as a second experiment.

```bash
python scripts/reconstruct_json.py
python -m pip install -r requirements.txt
python scripts/analyze.py
node scripts/test_core.cjs
```

Analysis generates local figures in `derived_figures/`; README graphics are compact SVG summaries of the same observations. The main and control data are not pooled with the pilot.

### Pilot archive (v2.1)

The original files remain at their original repository paths for provenance: [source v2.1](data/pilot/RoboQuiz_App_v2.1.js), [pilot JSON](roboquiz_1796123387670-69ne9i0_results.json), [pilot results](roboquiz_1796123387670-69ne9i0_results.csv), [pilot API calls](roboquiz_1796123387670-69ne9i0_api_calls.csv), [pilot human worksheet](roboquiz_1796123387670-69ne9i0_human_review.csv), [exploratory AI-assisted review](RoboQuiz_Expert_Review.csv). The exploratory review is not human-validated ground truth and is not used to estimate accuracy in the expanded experiment.

## 🎓 Future work

Classroom studies with instructors and students, independent expert review, item-difficulty calibration, additional LLM pairs, provider-controlled experiments, answer randomization and extension of the analytical controls to complex robotics tasks. No learning outcomes are claimed by this benchmark.

## 📚 Citation

Please cite the repository, version 3.0.0 and run ID `1796131343016-0lz2lwo`. The IEEE-format manuscript is in preparation; no published DOI or acceptance is asserted.

---

<div align="center">🤖 Robotics Education · 🧠 Cross-LLM Validation · 📊 Reproducible Experiments</div>
