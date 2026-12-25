"""Tests for the seeded synthetic dataset generator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from matcher.data_gen import generate_dataset


def test_deterministic_same_seed():
    """Two runs with seed=42 must produce identical datasets."""
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2


def test_counts():
    dataset = generate_dataset(seed=42)
    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["outcomes"]) == 1200


def test_schema():
    dataset = generate_dataset(seed=42)
    candidate = dataset["candidates"][0]
    assert set(candidate) == {
        "candidate_id", "city", "years_exp", "raw_skills", "resume_text",
    }
    job = dataset["jobs"][0]
    assert set(job) == {
        "job_id", "title", "required_skills", "preferred_skills", "created_at",
    }
    outcome = dataset["outcomes"][0]
    assert set(outcome) == {
        "candidate_id", "job_id", "applied_at", "shortlisted",
    }
    assert outcome["shortlisted"] in (0, 1)
