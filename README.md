# 🎵 Music Recommender with Confidence Scoring

A content-based music recommendation system that scores songs based on user preferences (genre, mood, energy) and provides **confidence scores** to indicate recommendation reliability.

## Key Features

- **Confidence Scoring (0.0-1.0)**: Each recommendation includes a confidence score reflecting how well it matches user preferences
- **Multiple Scoring Strategies**: EnergyFocused, GenreFirst, MoodFirst, Balanced
- **Diversity Penalty**: Optional feature to avoid recommending the same artist twice
- **Comprehensive Logging**: Tracks all queries, low-confidence warnings, and performance metrics
- **14 Comprehensive Tests**: Validates confidence scoring, matching quality, and edge cases

## How It Works

### System Architecture

![System Diagram](System%20Diagram.png)

The system follows a linear data flow: user input → retrieval of songs → scoring based on preferences → confidence evaluation → ranked output. Results are validated through 14 unit tests and human review, with logging tracking all operations throughout the pipeline.

**Key Components:**
- **Retriever**: Loads 50 songs from the database
- **Scoring Agent**: Calculates similarity scores using one of 4 strategies
- **Evaluator**: Converts scores to confidence values (0.0-1.0)
- **Testing & Human Review**: Validates correctness and checks for bias
- **Logging**: Tracks all queries and performance metrics

### Confidence Scoring Explained

Confidence = normalized score + bonus for exact matches
- **Base**: Score / Max_Possible_Score
- **Bonus**: +0.07 per exact match (genre, mood, close energy)
- **Result**: Capped at 1.0

#### Scoring Example (Balanced Strategy)
- Genre match: +1.0
- Mood match: +1.0
- Energy similarity: +0 to 1.0 (based on closeness)
- **Max score**: 3.0

#### Data Flow Example

User requests: "pop, happy, 0.8 energy"
↓
Score 50 songs using Balanced strategy
↓
Top songs: Love Story (2.99/3.0), Sunrise City (2.98/3.0)
↓
Calculate confidence: 2.99/3.0 + bonuses = 1.00
↓
Output: "Love Story - Confidence: 1.00 - Matches your pop preference, has happy mood, perfect energy match"

## Setup & Usage

### Installation
```bash
pip install -r requirements.txt
```

### Run the System
```bash
python src/main.py
```

### Run Tests
```bash
python -m pytest
```

## Test Results

✅ **14/14 tests passed**

### Test Coverage
- Confidence bounds (0.0-1.0)
- Perfect match detection (confidence > 0.9)
- Poor match detection (confidence < 0.7)
- Score-confidence correlation
- Edge cases (zero score, extreme energy, non-existent genre)

### Performance Results
Tested on 2 user profiles with 10 recommendations each:

| Profile | Avg Confidence | Min | Max | Low Confidence (<0.6) |
|---------|-------|-----|-----|-----------|
| High-Energy Pop | 0.90 | 0.79 | 1.00 | 0/10 |
| Chill Lofi | 0.59 | 0.38 | 1.00 | 6/10 |
| **Overall** | **0.74** | **0.38** | **1.00** | **6/20** |

## Design Decisions

1. **Confidence Scoring**: Provides transparency—users see how confident the system is in each recommendation
2. **Balanced Strategy**: Equal weighting (genre, mood, energy) works well for diverse preferences
3. **Logging**: Tracks all operations for debugging and evaluation
4. **Multiple Strategies**: Shows how weighting changes recommendations

## Limitations & Biases

- **Small catalog** (50 songs): Limited real-world applicability
- **Genre bias**: Perfect matches on genre/mood inflate confidence; songs with only energy match get low confidence
- **No temporal context**: Doesn't account for user mood evolution or listening history
- **Lofi challenges**: Genre has limited exact matches, forcing lower confidence recommendations
- **Energy weighting**: Songs with close energy but mismatched genre/mood still score reasonably well

## Reliability & Evaluation

### What Worked Well ✅
- Perfect matches (3/3 attributes) reliably achieve 0.99-1.00 confidence
- Test coverage for boundary conditions (zero score, energy extremes)
- Logging catches low-confidence recommendations for review

### What Needs Improvement ⚠️
- Some genres (lofi, reggae) lack sufficient exact matches
- Confidence can be misleading when only energy matches
- Small dataset makes generalization difficult

## Reflection

**What This Teaches About AI Systems:**
- Simple scoring rules feel "smart" to users, even when deterministic
- Numbers have outsized impact—small weighting changes dramatically alter recommendations
- Confidence scores are only as good as the underlying scoring logic

**Potential Misuse:**
- Users might over-trust high confidence scores without understanding the scoring method
- Could entrench filter bubbles if confidence reinforces genre/mood preferences
- Small dataset provides false sense of comprehensiveness

**Surprises During Testing:**
- Lofi + chill profile had much lower confidence (0.59 vs 0.90) due to fewer exact matches
- Energy similarity alone can score reasonably well even with genre/mood mismatch
- Diversity penalty significantly impacts recommendation quality for small catalogs

## Next Steps

- Expand dataset beyond 50 songs
- Add serendipity factor (occasional off-genre recommendations)
- Test with real users on different preference profiles
- Build adaptive weighting based on user feedback
- Implement collaborative filtering (user-user similarity)

## Files

- `src/main.py` - Application entry point with logging
- `src/recommender.py` - Core logic (strategies, confidence calculation)
- `tests/test_recommender.py` - 14 unit tests
- `data/songs.csv` - 50 songs with 10 audio features
- `logs/recommender.log` - Execution logs
