<div align="center">

<img src="assets/roboquiz-banner.svg" alt="RoboQuiz-Judge" width="100%">

[![React Native](https://img.shields.io/badge/React_Native-20232A?logo=react&logoColor=61DAFB)](https://reactnative.dev/)
[![Expo](https://img.shields.io/badge/Expo-111827?logo=expo&logoColor=white)](https://expo.dev/)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-4338CA)](https://openrouter.ai/)
![Version](https://img.shields.io/badge/version-2.1.0-047857)
![Status](https://img.shields.io/badge/status-research_prototype-64748b)

An educational robotics quiz application with cross-model question validation and a reproducible LLM benchmark.

[Overview](#-overview) · [Architecture](#-architecture) · [Results](#-experimental-results) · [Quick start](#-quick-start) · [Dataset](#-research-artifacts)

</div>

## 🤖 Overview

RoboQuiz-Judge investigates whether a second large language model (LLM) can act as a quality gate for automatically generated multiple-choice questions in robotics education. The React Native application supports interactive practice and an automated experimental mode with detailed inference logs.

- **Quiz Mode:** ten questions, five alternatives each, immediate answer feedback and explanations. Ling generates questions and GPT-OSS independently evaluates them before presentation.
- **Benchmark Mode:** 30 scheduled questions across three difficulty levels and five robotics topics. The two models exchange generator and judge roles, with matched topic/difficulty slots.
- **Research instrumentation:** raw API requests and responses, provider identity when reported, latency, token usage, costs, schema failures, verdicts and checkpoint/resume support.
- **Extensibility:** model IDs can be replaced in the source to investigate alternative LLM pairs.

<p align="center"><img src="assets/interface-modes.svg" alt="Schematic of the two operating modes" width="100%"></p>

*Illustrative interface schematic, not an application screenshot.*

## 🧠 Architecture

```mermaid
flowchart TD
    A["Topic + difficulty"] --> B["Generator LLM"]
    B --> C{"Valid question schema?"}
    C -->|No| F["Retry within attempt budget / record failure"]
    C -->|Yes| D["Other LLM: independent judge"]
    D --> E{"Valid judge response?"}
    E -->|No| F
    E -->|Yes| G{"All acceptance conditions met?"}
    G -->|Yes| H["Accept question"]
    G -->|No| I["Reject question"]
    F --> J["Benchmark logs"]
    H --> J
    I --> J
    H --> K["Quiz presentation"]
```

The generator supplies a question, five distinct alternatives, a zero-based correct-answer index and a scientific explanation. The judge receives the question and alternatives, topic and difficulty, but not the generator's answer, identity or explanation.

### Acceptance rule

A structurally valid question is accepted only when the judge independently identifies exactly one correct option matching the generator's index, reports no ambiguity and satisfies all five binary criteria:

| Criterion | Purpose |
|---|---|
| Scientific correctness | Assess the technical premise and defensible answer |
| Clarity | Identify unclear wording |
| Difficulty match | Assess the requested cognitive complexity |
| Topic relevance | Verify robotics-domain alignment |
| Distractor quality | Assess the incorrect alternatives |

In mathematical notation, with generator index $k$, judge answer set $S$, ambiguity indicator $b$ and criterion indicators $c_i$:

$$
A(q,j)=\mathbf{1}[S=\{k\}](1-b)\prod_{i=1}^{5}c_i.
$$

Schema or API failures can be retried up to two attempts per benchmark stage. Semantic rejection is not retried in Benchmark Mode. Quiz Mode instead allows up to three generation/validation cycles per question. A failed or rejected question is not presented as an approved quiz item.

## 🧪 Experimental protocol

| Parameter | Configuration |
|---|---|
| Generator / judge candidates | [Ling 3.0 Flash](https://openrouter.ai/inclusionai/ling-3.0-flash) and [GPT-OSS-120B](https://openrouter.ai/openai/gpt-oss-120b) |
| Scheduled slots | 30 (15 per generator) |
| Difficulty | Easy, Medium, Hard — 10 each |
| Benchmark topics | Industrial, Mobile, Collaborative, Humanoid and Service Robotics |
| Temperature | Generator: 0.7; judge: 0 |
| Output budget | 2,048 tokens per call |
| Timeout | 90 seconds per call |
| Routing | OpenRouter default; provider logged when available |
| Baselines | E1: Ling alone; E2: GPT-OSS alone |
| Cross-validation | E3: Ling → GPT-OSS; E4: GPT-OSS → Ling |

Each baseline reuses its corresponding generated question rather than invoking the generator again. There are 60 planned API calls before retries or skipped stages.

## 📊 Experimental results

Recorded benchmark: December 1, 2026 · Run ID `1796123387670-69ne9i0`.

| Requested slots | Valid generations | Completed judgments | Accepted |
| :---: | :---: | :---: | :---: |
| 30 | 28 | 27 | 26 |
| API attempts | Reported total tokens | Recorded API cost | Wall-clock duration |
| 65 | 75,224 | US$ 0.01023 | 6 min 04 s |

The acceptance yield was 26/30 (86.67%). Among completed judgments, 26/27 (96.30%) were accepted. This is a model-based acceptance rate, not independently established scientific accuracy.

<p align="center"><img src="assets/benchmark-outcomes.svg" alt="Accepted, rejected and failed slots by difficulty" width="100%"></p>

| Outcome | Ling → GPT-OSS | GPT-OSS → Ling |
|---|---:|---:|
| Scheduled | 15 | 15 |
| Valid generations | 13 | 15 |
| Completed judgments | 13 | 14 |
| Accepted | 13 | 13 |
| Semantic rejection | 0 | 1 |
| Terminal processing failure | 2 | 1 |

<p align="center"><img src="assets/api-latency.svg" alt="Mean API latency by model and role" width="100%"></p>

### Computational profile

| Model / role | Calls | Reported total tokens | Recorded cost (USD) |
|---|---:|---:|---:|
| Ling / generator | 18 | 28,517 | 0.002341 |
| Ling / judge | 17 | 21,739 | 0.002177 |
| GPT-OSS / generator | 17 | 13,297 | 0.003431 |
| GPT-OSS / judge | 13 | 11,671 | 0.002285 |

Ten API attempts failed: eight due to incomplete output at the token limit and two due to invalid question schemas. The benchmark records successful retries as well as terminal failures. Provider routing varies across calls; latency and cost therefore describe this particular deployment and execution, not intrinsic model performance. Provider-reported reasoning-token fields also require caution when they exceed reported completion tokens.

### 🔍 Technical review

A supplementary AI-assisted review assessed all 28 valid questions: 16 were accepted and 12 flagged for revision. This review is exploratory and not a human-validated ground truth. Human verification remains pending in the supplied review file. Agreement between generator and judge does not establish scientific correctness, and no classroom learning outcomes have yet been measured.

## 🚀 Quick start

### Run with Expo Snack

1. Open [Expo Snack](https://snack.expo.dev/) and create a new project.
2. Copy the contents of [RoboQuiz_App.js](RoboQuiz_App.js) into the Snack project's `App.js`.
3. Add the Expo dependencies `expo-file-system` and `expo-sharing`. Use a compatible Expo SDK supporting `expo-file-system/legacy`.
4. Obtain a personal [OpenRouter API key](https://openrouter.ai/keys). Configure `LING_API_KEY` in a private development copy; optionally configure `GPT_OSS_API_KEY` or leave it empty to reuse the first key.
5. Run in the web preview or a compatible Expo client. Choose Quiz Mode or Open Benchmark.

> [!WARNING]
> Never publish real API keys or distribute a client application containing secrets. Client-side credentials are visible to users. Use private testing only; a production deployment should use a secure server-side API proxy. OpenRouter requests may incur charges.

### Run the benchmark

Select **Open Benchmark → Run Benchmark (30 questions)**. The application saves stage checkpoints in browser local storage or the native document directory. Pause/resume is available; export all four files after completion. Export before deleting an existing run.

## 📁 Research artifacts

All links below point to the actual files in this repository.

| Artifact | Contents |
|---|---|
| [Application source](RoboQuiz_App.js) | React Native implementation |
| [Full JSON](roboquiz_1796123387670-69ne9i0_results.json) | Configuration, questions, raw API logs and run summary |
| [Results CSV](roboquiz_1796123387670-69ne9i0_results.csv) | 60 condition-level rows, including reused baselines |
| [API calls CSV](roboquiz_1796123387670-69ne9i0_api_calls.csv) | 65 individual API attempts |
| [Human review template](roboquiz_1796123387670-69ne9i0_human_review.csv) | Blinded questions for independent assessment |
| [AI-assisted technical review](RoboQuiz_Expert_Review.csv) | 28 reviewed questions, comments and pending human confirmation |

The JSON and CSV files preserve the observed experimental records. Figures in `assets/` summarize these data; they do not represent new experiments.

## 🎓 Educational applications and future work

RoboQuiz-Judge is designed for robotics practice, formative assessment and teacher-assisted question-bank preparation. Future work includes classroom evaluation with students and instructors, independent expert annotation, measuring learning outcomes and difficulty calibration, testing additional LLM pairs, controlling inference providers, and larger repeated benchmarks. It is a research prototype rather than a certified assessment system.

## 📚 Citation

If you use the software or dataset, cite the [RoboQuiz-Judge repository](https://github.com/vitor-souza-ime/roboquiz-judge), version 2.1.0, and the benchmark run identifier above. A research manuscript is in preparation; no publication status or DOI is asserted here.

---

<div align="center">

🤖 Robotics Education · 🧠 Large Language Models · 📊 Reproducible Experiments

</div>
