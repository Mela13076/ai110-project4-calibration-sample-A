# Music Recommender with Confidence Scoring

This project extends a starter content-based music recommender into a more reliable AI-style recommendation system with confidence scoring, strategy specialization, and evaluation tests.

## 1) Base Project and Original Scope

**Base project identified:** CodePath Project 4 starter music recommender.

**Original goal and capabilities:**
- Load a CSV song catalog.
- Score songs from user preferences.
- Return top-k recommendations.

**How this project extends the base:**
- Adds confidence scoring from 0.0 to 1.0.
- Adds multiple scoring strategies (Energy-Focused, Genre-First, Mood-First, Balanced).
- Adds reliability checks with low-confidence warnings and a unit test harness.

## 2) Substantial AI Feature Added

This project adds a **reliability mechanism** integrated into the main recommendation flow:
- Every recommendation includes a confidence score derived from normalized strategy score plus match bonuses.
- The runtime emits warnings for low-confidence recommendations.
- The system behavior changes meaningfully because users can see recommendation quality, not just rank order.

## 3) System Architecture

![System Diagram](System%20Diagram.png)

Data flow:
1. User provides preferences (`genre`, `mood`, `energy`).
2. Retriever loads the song catalog from `data/songs.csv` (50 songs).
3. A scoring strategy computes per-song scores.
4. Evaluator computes confidence (0.0 to 1.0).
5. System returns ranked recommendations with explanations.
6. Reliability checks log low-confidence warnings.
7. Tests validate confidence behavior and edge cases.

## 4) End-to-End Demonstration

### Installation
```bash
pip install -r requirements.txt
```

### Run the system
```bash
python src/main.py
```

### Run tests
```bash
python -m pytest
```

Current test suite status: **14/14 passed**.
![alt text](<Test Suite Harness.png>)
### Example behavior
Example input profile:
- `genre=pop`
- `mood=happy`
- `energy=0.8`

Typical top output includes songs with high confidence (near 1.00) when all attributes match.

## 5) Reliability and Evaluation

Implemented reliability components:
- **Input-to-output confidence scoring** for every recommendation.
- **Low-confidence warning threshold** (`confidence < 0.6`) in runtime logs.
- **Evaluation harness** with 14 tests in `tests/test_recommender.py`.

Guardrail/evaluator examples:
1. Perfect matches receive high confidence (`> 0.9`) and rank first.
2. Poor or mismatched songs receive low confidence (often `< 0.7`).
3. Non-existent genre/mood requests still return results, but confidence remains low.

## 6) Design Decisions

1. Confidence is explicit so users can interpret recommendation reliability.
2. Balanced strategy provides robust default behavior across mixed preferences.
3. Multiple strategies make weighting tradeoffs observable and testable.
4. Console logging provides transparent runtime behavior without writing log files.

## 7) Limitations

- Small catalog (50 songs) limits diversity and realism.
- Metadata-only scoring (no user history) can cause shallow personalization.
- Confidence quality depends on heuristic weights rather than learned calibration.

## 8) Reflection: AI Collaboration and System Design

How AI was used during development:
- Used AI assistance to draft confidence formulas, test ideas, and edge-case checks.
- Used AI to refine explanations and improve readability of outputs.

Helpful AI suggestion:
- Add explicit tests for confidence boundaries (`0.0 <= confidence <= 1.0`) and correlation between rank and confidence. This improved reliability quickly.

Flawed AI suggestion:
- Early AI guidance over-emphasized energy-only weighting, which reduced recommendation quality for users who cared more about genre/mood. This was corrected by adding and using the Balanced strategy.

System limitations and future improvements:
- Expand dataset size and metadata richness.
- Add user-history signals and feedback-driven weight adaptation.
- Add a calibration report script that summarizes confidence quality over fixed scenarios.

## 9) Files

- `src/main.py` - Entry point and demonstration runner.
- `src/recommender.py` - Core scoring and confidence logic.
- `tests/test_recommender.py` - Unit tests for reliability behavior.
- `data/songs.csv` - Song catalog used by retrieval/scoring.
- `model_card.md` - Model documentation and reflection.
