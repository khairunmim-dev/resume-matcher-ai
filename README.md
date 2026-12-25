# Resume Matcher AI

A reproducible Python ML project that matches candidates to job postings.
Week 1 sets up the repository and a seeded synthetic dataset, so any
reviewer can clone the repo and reproduce the exact same data and test
results on a normal laptop CPU — with zero paid API keys.

## Setup (3 steps)

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd resume-matcher-ai

# 2. Create a virtual environment and install pinned dependencies
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Generate the synthetic dataset (fixed seed = identical every run)
PYTHONPATH=src python -m matcher.data_gen
```

## Run the tests

```bash
python -m pytest tests/ -q
```

The key test calls `generate_dataset(seed=42)` twice and asserts both runs
are identical, proving deterministic reproducibility.

## Sample output

Running step 3 writes three JSONL files to `data/synthetic/`:

| File | Records |
| --- | --- |
| `candidates.jsonl` | 300 |
| `jobs.jsonl` | 60 |
| `outcomes.jsonl` | 1,200 |

Candidates carry realistic messiness — mixed casing (`Python` vs `python `),
skill aliases (`Node.js` vs `NodeJS`), and sparse fresh-grad profiles.
Outcomes span 6 months of timestamps, and shortlisting is more likely when
a candidate's skills overlap a job's required skills.

## Project structure

```
resume-matcher-ai/
├── src/matcher/
│   ├── data_gen.py     # seeded synthetic dataset generator (Week 1)
│   ├── taxonomy/       # skill normalization (Week 2)
│   ├── ranking/        # matching engine (Week 3)
│   ├── api/            # FastAPI backend (Week 3)
│   └── safety/         # fairness & safe-advice checks (Week 4)
├── tests/
│   └── test_data_gen.py
├── data/synthetic/     # generated JSONL output
├── requirements.txt    # pinned dependency versions
└── .env.example        # placeholder config only — never commit real keys
```

## Roadmap

- **Week 1:** Project setup & skill data plan (this milestone)
- **Week 2:** SQL features & resume parsing
- **Week 3:** Matching engine & FastAPI backend
- **Week 4:** Fairness checks & safe AI advice
- **Week 5:** Quality tests, red-teaming & docs
- **Week 6:** Final release & walkthrough
