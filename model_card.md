# Model Card: VibeFinder

## 1. Model Name

VibeFinder

## 2. Intended Use

VibeFinder is a classroom recommender system that generates top-k song recommendations from structured preferences:
- preferred genre
- preferred mood
- preferred energy (0.0 to 1.0)

It is intended for learning and analysis, not production use.

## 3. Base Project Context

This system extends the CodePath Project 4 starter recommender.

Starter scope:
- load songs from CSV,
- score songs using simple heuristics,
- return ranked recommendations.

Extension scope in this version:
- confidence scoring,
- multiple scoring strategies,
- reliability checks and tests.

## 4. How the Model Works

Each song receives a strategy-specific score based on how well it matches user preferences.

Current default demonstration strategy (`Balanced`):
- genre match: +1.0
- mood match: +1.0
- energy similarity: +0.0 to +1.0 based on closeness

A confidence value is then computed:
- normalize by strategy max score,
- add a small bonus for exact/close matches,
- cap at 1.0.

Final output includes:
- song metadata,
- raw score,
- confidence,
- explanation text.

## 5. Data

Dataset: `data/songs.csv`

- 50 songs.
- Includes features such as genre, mood, energy, tempo, valence, danceability, and acousticness.
- No user-history or behavioral feedback data is included.

Missing signals:
- long-term listener history,
- contextual factors (time, activity, session intent),
- popularity and freshness dynamics.

## 6. Strengths

- Transparent recommendations: users see both rank and confidence.
- Handles mixed preferences better with Balanced strategy than energy-only weighting.
- Provides understandable explanations for why songs were selected.
- Includes tests for confidence bounds, ranking consistency, and edge cases.

## 7. Limitations and Bias

- Small catalog limits coverage and diversity.
- Heuristic scoring can over-reward single dimensions in some strategies.
- Confidence is heuristic calibration, not statistically learned uncertainty.
- Users with niche tastes may get lower-confidence outputs due to sparse matches.

## 8. Evaluation Summary

Evaluation methods:
- automated unit tests (`python -m pytest`),
- manual review of end-to-end outputs for multiple user profiles.

Observed behavior:
- exact matches tend to produce high confidence,
- partial/mismatched items are still returned but with lower confidence,
- low-confidence warnings identify weaker recommendation sets.

## 9. AI Collaboration Reflection

How AI assistance was used:
- generated and refined confidence-scoring ideas,
- proposed additional edge-case tests,
- helped improve explanation wording and documentation clarity.

One helpful AI suggestion:
- add explicit confidence boundary tests and mismatch tests, which improved reliability confidence.

One flawed AI suggestion:
- over-prioritize energy weighting early on; this harmed genre/mood alignment for some users and was corrected by emphasizing the Balanced strategy.

## 10. Future Work

- Add a standalone evaluation script with aggregate calibration metrics.
- Expand catalog size and metadata richness.
- Add user feedback loops for adaptive weighting.
- Improve diversity control to reduce repeated artists/genres while preserving quality.
