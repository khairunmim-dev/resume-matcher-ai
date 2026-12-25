"""Seeded synthetic dataset generator for the Resume Matcher AI project.

Generates candidates, job postings, and application outcomes. A fixed seed
makes every run produce byte-identical output, so any reviewer can clone the
repo, run one command, and reproduce the exact same dataset and test results
on a normal laptop CPU with zero paid API keys.
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DATE = datetime(2026, 1, 1, tzinfo=timezone.utc)
WINDOW_DAYS = 180  # 6 months of timestamps

CITIES = [
    "Dhaka", "Chattogram", "Khulna", "Rajshahi", "Sylhet",
    "Barishal", "Rangpur", "Cumilla", "Narayanganj", "Gazipur",
]

# Canonical skill -> messy variants seen in real resumes (mixed casing,
# aliases, stray spaces). Candidates use the messy forms; the canonical
# name is what later weeks will normalize to.
SKILL_VARIANTS = {
    "Python": ["Python", "python", "PYTHON", "python "],
    "JavaScript": ["JavaScript", "javascript", "JS", "js"],
    "Node.js": ["Node.js", "NodeJS", "node.js", "Node"],
    "React": ["React", "react", "React.js", "reactjs"],
    "SQL": ["SQL", "sql", "Sql"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "Excel": ["Excel", "excel", "MS Excel"],
    "SEO": ["SEO", "seo", "Search Engine Optimization"],
    "Digital Marketing": ["Digital Marketing", "digital marketing"],
    "Java": ["Java", "java"],
    "C++": ["C++", "c++", "CPP"],
    "Django": ["Django", "django"],
    "FastAPI": ["FastAPI", "fastapi", "Fast Api"],
    "scikit-learn": ["scikit-learn", "sklearn", "Scikit-Learn"],
    "Pandas": ["Pandas", "pandas"],
    "HTML": ["HTML", "html"],
    "CSS": ["CSS", "css"],
    "Git": ["Git", "git", "GitHub"],
    "Communication": ["Communication", "communication"],
    "Data Analysis": ["Data Analysis", "data analysis"],
}

JOB_TITLES = [
    "Junior Python Developer", "Machine Learning Intern", "Data Analyst",
    "Frontend Developer", "Backend Developer", "SEO Executive",
    "Digital Marketing Executive", "Software Engineer", "AI Intern",
    "Full Stack Developer",
]


def _messy(rng: random.Random, canonical: str) -> str:
    """Return a realistic messy variant of a canonical skill name."""
    return rng.choice(SKILL_VARIANTS[canonical])


def _timestamp(rng: random.Random, start_day: int, end_day: int) -> str:
    """Random ISO timestamp between two day offsets from BASE_DATE."""
    day = rng.randint(start_day, end_day)
    moment = BASE_DATE + timedelta(
        days=day,
        hours=rng.randint(0, 23),
        minutes=rng.randint(0, 59),
        seconds=rng.randint(0, 59),
    )
    return moment.isoformat().replace("+00:00", "Z")


def generate_dataset(seed: int = 42, n_candidates: int = 300,
                     n_jobs: int = 60, n_outcomes: int = 1200) -> dict:
    """Generate the full synthetic dataset deterministically from ``seed``.

    Returns a dict with ``candidates``, ``jobs`` and ``outcomes`` lists.
    Calling this twice with the same seed returns identical data.
    """
    rng = random.Random(seed)
    canonical_skills = sorted(SKILL_VARIANTS)

    candidates = []
    candidate_canonical = []  # parallel list for outcome realism
    for i in range(1, n_candidates + 1):
        # Experience: many fresh grads / juniors, fewer seniors.
        years_exp = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 8, 10, 12],
            weights=[18, 20, 16, 12, 10, 8, 6, 5, 3, 2],
        )[0]
        # Sparse profiles: ~15% list only 1-2 skills.
        if rng.random() < 0.15:
            skill_count = rng.randint(1, 2)
        else:
            skill_count = rng.randint(3, 7)
        chosen = rng.sample(canonical_skills, skill_count)
        raw_skills = [_messy(rng, skill) for skill in chosen]
        city = rng.choice(CITIES)
        if years_exp == 0:
            resume_text = (
                f"Fresh graduate based in {city} looking for an entry-level "
                f"role. Skills include {', '.join(raw_skills)}. "
                f"Eager to learn and grow with a supportive team."
            )
        else:
            resume_text = (
                f"Professional based in {city} with {years_exp} years of "
                f"experience. Core skills: {', '.join(raw_skills)}. "
                f"Looking for the next step in my career."
            )
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })
        candidate_canonical.append(set(chosen))

    jobs = []
    job_canonical = []
    job_created_day = []
    for j in range(1, n_jobs + 1):
        required = rng.sample(canonical_skills, rng.randint(3, 5))
        remaining = [s for s in canonical_skills if s not in required]
        preferred = rng.sample(remaining, rng.randint(2, 3))
        created_day = rng.randint(0, WINDOW_DAYS - 30)
        jobs.append({
            "job_id": f"J{j:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": [_messy(rng, s) for s in required],
            "preferred_skills": [_messy(rng, s) for s in preferred],
            "created_at": _timestamp(rng, created_day, created_day),
        })
        job_canonical.append(set(required))
        job_created_day.append(created_day)

    outcomes = []
    for _ in range(n_outcomes):
        cand_idx = rng.randrange(n_candidates)
        job_idx = rng.randrange(n_jobs)
        # Shortlisting is more likely when skills overlap (realistic signal
        # for the Week 3 matching engine to learn from).
        overlap = len(candidate_canonical[cand_idx] & job_canonical[job_idx])
        required_count = len(job_canonical[job_idx])
        match_ratio = overlap / required_count if required_count else 0
        shortlist_prob = 0.05 + 0.75 * match_ratio
        shortlisted = 1 if rng.random() < shortlist_prob else 0
        applied_day = rng.randint(
            job_created_day[job_idx],
            min(job_created_day[job_idx] + 30, WINDOW_DAYS),
        )
        outcomes.append({
            "candidate_id": candidates[cand_idx]["candidate_id"],
            "job_id": jobs[job_idx]["job_id"],
            "applied_at": _timestamp(rng, applied_day, applied_day),
            "shortlisted": shortlisted,
        })

    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_dataset(dataset: dict, out_dir: Path) -> None:
    """Write the dataset as JSONL files (sorted keys = stable bytes)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("candidates", "jobs", "outcomes"):
        path = out_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8") as fh:
            for record in dataset[name]:
                fh.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = repo_root / "data" / "synthetic"
    dataset = generate_dataset(seed=42)
    write_dataset(dataset, out_dir)
    print(f"Wrote {len(dataset['candidates'])} candidates, "
          f"{len(dataset['jobs'])} jobs, "
          f"{len(dataset['outcomes'])} outcomes to {out_dir}")


if __name__ == "__main__":
    main()
