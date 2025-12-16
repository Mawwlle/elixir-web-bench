# elixir-web-bench

![License](https://img.shields.io/github/license/Mawwlle/elixir-web-bench?style=flat&logo=opensourceinitiative&logoColor=white&color=blue) [![OSA-improved](https://img.shields.io/badge/improved%20by-OSA-yellow)](https://github.com/aimclub/OSA)

Built with:

![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?style=flat&logo=FastAPI&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243.svg?style=flat&logo=NumPy&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063.svg?style=flat&logo=Pydantic&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB.svg?style=flat&logo=Python&logoColor=white)

---

## Overview

This project delivers a straightforward benchmark that lets developers gauge how an Elixir web service stacks up against a Python counterpart in common request scenarios. By supplying ready-to-run examples and clear results, it helps teams make informed decisions about performance and developer-experience trade-offs when choosing a backend language.

> ❗ **Note on code quality** – The benchmark applications are intentionally _not_ highly-optimized or production-ready. In real-world projects we seldom deal with perfectly clean code, so the samples mimic everyday conditions: quick-and-dirty but functional. The goal is to compare frameworks, not showcase ideal coding style.

---

## Table of Contents

- [Overview](#overview)
- [Core features](#core-features)
- [Installation](#installation)
- [Getting Started](#getting-started)
- [Results](#results)
- [Contributing](#contributing)
- [License](#license)
- [Citation](#citation)

---

## Core features

1. **Side-by-side Elixir & Python web services**: Fully implemented Phoenix (Elixir) and FastAPI (Python) applications expose identical `/hello`, `/user/{id}`, and `/aggregation` endpoints to enable a fair, apples-to-apples performance comparison.
2. **Reproducible database layer**: A Docker-Compose file spins up a PostgreSQL instance pre-configured with user data via Elixir mix seeds, guaranteeing both services query the same dataset under identical conditions.
3. **Representative endpoint workloads**: The benchmark covers three workload tiers—static text, single-row fetch, and in-memory aggregation—to measure framework overhead, I/O performance, and CPU-bound processing respectively.
4. **Load-testing workflow**: Step-by-step `wrk` commands (high concurrency, 30-second runs) are provided to generate throughput and latency metrics for each endpoint on both stacks.

---

## Installation

Prerequisite: **Python ≥ 3.13**

1. Clone the repository:

   ```bash
   git clone https://github.com/Mawwlle/elixir-web-bench
   ```

2. Navigate to the project directory:

   ```bash
   cd elixir-web-bench
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

---

## Getting Started

Run the benchmark locally and reproduce the load-tests shown below.

1. Start PostgreSQL (Docker required):

   ```bash
   # from the project root
   docker compose up -d
   ```

2. Launch the Elixir (Phoenix) app:

   ```bash
   cd benchmark_app_ex

   # seed the database
   mix run priv/repo/seeds.exs

   # build the release
   MIX_ENV=prod mix release

   # run the release (4000 is expected by the wrk commands below)
   PORT=4000 \
   MIX_ENV=prod PHX_SERVER=true \
   DATABASE_URL=postgres://benchmark_user:benchmark_pass@localhost:5432/benchmark_prod \
   SECRET_KEY_BASE=rZuPl/XI5PYgnbQEtLzvPBuk6HulNpLypaYCpIous08saQ6EgUyU3LXNIedXOBry \
   _build/prod/rel/benchmark_app_ex/bin/benchmark_app_ex start
   ```

3. (Optional) Run the same `wrk` load-tests:

   ```bash
   # Simple hello world
   wrk -t12 -c400 -d30s http://localhost:4000/hello

   # Simple DB query
   wrk -t12 -c400 -d30s http://localhost:4000/user/1

   # Complex aggregation
   wrk -t12 -c400 -d30s http://localhost:4000/aggregation
   ```

A comparable FastAPI implementation is included; you can reuse the same `wrk` commands against its endpoints to compare results.

---

## Results

All numbers were gathered on a **MacBook Air M3** using the `wrk` invocations listed above.

![Base performance comparing](./results/base_performance.png)
![Data transfer](./results/additional_data.png)

While FastAPI could certainly be further optimized (the author’s main day-job language is Python!), the preliminary data already illustrates Phoenix’s strength in concurrency-heavy scenarios. The experiment purposely did _not_ try to micro-tune either stack—remember, the objective is to capture out-of-the-box developer experience and performance.

> “Maybe it would be fairer to pit Elixir against Django, but the results would likely show the same tendency.” – original author

---

## Contributing

• **[Report Issues](https://github.com/Mawwlle/elixir-web-bench/issues)** – Submit bugs or feature requests.

• **[Submit Pull Requests](https://github.com/Mawwlle/elixir-web-bench/tree/master/.github/CONTRIBUTING.md)** – Learn more about contributing to elixir-web-bench.

---

## License

This project is licensed under the Apache License 2.0. See the [LICENSE](https://github.com/Mawwlle/elixir-web-bench/tree/master/LICENSE) file for details.

---

## Citation

If you use this software, please cite it as below.

### APA

Mawwlle (2025). *elixir-web-bench repository* [Computer software]. https://github.com/Mawwlle/elixir-web-bench

### BibTeX

```bibtex
@misc{elixir-web-bench,
  author       = {Mawwlle},
  title        = {elixir-web-bench repository},
  year         = {2025},
  publisher    = {GitHub},
  howpublished = {\url{https://github.com/Mawwlle/elixir-web-bench}},
  url          = {https://github.com/Mawwlle/elixir-web-bench}
}
```

---
