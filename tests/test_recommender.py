"""
Tests for the Music Recommender with Confidence Scoring
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.recommender import (
    recommend_songs,
    calculate_confidence,
    BalancedStrategy,
    EnergyFocusedStrategy
)


# ============================================================================
# CONFIDENCE SCORING TESTS
# ============================================================================


def make_test_songs():
    """Create a small test dataset with diverse songs."""
    return [
        {
            'id': 1,
            'title': 'Perfect Pop Match',
            'artist': 'Test Artist',
            'genre': 'pop',
            'mood': 'happy',
            'energy': 0.8,
            'tempo_bpm': 120,
            'valence': 0.9,
            'danceability': 0.8,
            'acousticness': 0.2
        },
        {
            'id': 2,
            'title': 'Chill Lofi',
            'artist': 'Test Artist',
            'genre': 'lofi',
            'mood': 'chill',
            'energy': 0.4,
            'tempo_bpm': 80,
            'valence': 0.6,
            'danceability': 0.5,
            'acousticness': 0.9
        },
        {
            'id': 3,
            'title': 'Mismatched Rock',
            'artist': 'Test Artist',
            'genre': 'rock',
            'mood': 'intense',
            'energy': 0.9,
            'tempo_bpm': 150,
            'valence': 0.5,
            'danceability': 0.7,
            'acousticness': 0.1
        },
        {
            'id': 4,
            'title': 'Pop But Sad',
            'artist': 'Test Artist',
            'genre': 'pop',
            'mood': 'sad',
            'energy': 0.3,
            'tempo_bpm': 90,
            'valence': 0.3,
            'danceability': 0.4,
            'acousticness': 0.7
        }
    ]


# ============================================================================
# CATEGORY 1: Basic Confidence Properties
# ============================================================================

def test_confidence_is_between_0_and_1():
    """Test that all confidence scores are between 0.0 and 1.0."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    for song, score, confidence, explanation in recommendations:
        assert 0.0 <= confidence <= 1.0, f"Confidence {confidence} is out of bounds"


def test_confidence_is_float_type():
    """Test that confidence is returned as a float."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=1, strategy=strategy)
    song, score, confidence, explanation = recommendations[0]
    
    assert isinstance(confidence, float), f"Confidence should be float, got {type(confidence)}"


def test_returns_4_tuple():
    """Test that recommendations return 4-tuple format."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=2, strategy=strategy)
    
    assert len(recommendations) > 0, "Should return recommendations"
    for rec in recommendations:
        assert len(rec) == 4, f"Expected 4-tuple, got {len(rec)}-tuple"


# ============================================================================
# CATEGORY 2: Perfect vs Poor Matches
# ============================================================================

def test_perfect_match_high_confidence():
    """Test that a perfect match has confidence > 0.9."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # First recommendation should be the perfect match (id=1)
    top_song, top_score, top_confidence, _ = recommendations[0]
    assert top_song['id'] == 1, "Perfect match should be ranked first"
    assert top_confidence > 0.9, f"Perfect match should have confidence > 0.9, got {top_confidence}"


def test_poor_match_low_confidence():
    """Test that a poor match has lower confidence."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # Chill Lofi song should have lowest confidence (no matches, far energy)
    worst_song, worst_score, worst_confidence, _ = recommendations[-1]
    assert worst_song['id'] == 2, "Chill Lofi should be ranked last (no matches, far energy)"
    assert worst_confidence < 0.7, f"Poor match should have confidence < 0.7, got {worst_confidence}"


def test_partial_match_medium_confidence():
    """Test that a partial match (2 out of 3 attributes) has medium confidence."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # "Pop But Sad" has genre match but wrong mood and energy
    for song, score, confidence, _ in recommendations:
        if song['id'] == 4:  # Pop But Sad
            assert 0.3 < confidence < 0.8, f"Partial match confidence should be medium, got {confidence}"
            break


# ============================================================================
# CATEGORY 3: Score vs Confidence Correlation
# ============================================================================

def test_higher_score_higher_confidence():
    """Test that higher scores generally produce higher confidence."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # First recommendation should have higher confidence than last
    first_confidence = recommendations[0][2]
    last_confidence = recommendations[-1][2]
    
    assert first_confidence > last_confidence, "Top ranked song should have higher confidence than lowest"


def test_near_max_score_high_confidence():
    """Test that near-maximum score produces confidence close to 1.0."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=1, strategy=strategy)
    song, score, confidence, _ = recommendations[0]
    
    max_score = strategy.max_score()
    score_ratio = score / max_score
    
    # If score is near max (>90%), confidence should be high
    if score_ratio > 0.9:
        assert confidence > 0.85, f"Near-max score should have high confidence, got {confidence}"


def test_low_score_low_confidence():
    """Test that low scores produce lower confidence."""
    songs = make_test_songs()
    # User wants something that doesn't match any song well
    user_prefs = {'genre': 'jazz', 'mood': 'sad', 'energy': 0.2}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # All recommendations should have relatively low confidence
    avg_confidence = sum(rec[2] for rec in recommendations) / len(recommendations)
    assert avg_confidence < 0.6, f"Poor overall matches should have low avg confidence, got {avg_confidence}"


# ============================================================================
# CATEGORY 4: Edge Cases
# ============================================================================

def test_zero_score_low_confidence():
    """Test that a song with very low score has low confidence."""
    songs = make_test_songs()
    # User wants something completely opposite to all songs
    user_prefs = {'genre': 'metal', 'mood': 'aggressive', 'energy': 1.0}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # All songs should have low confidence since nothing matches
    for song, score, confidence, _ in recommendations:
        assert confidence < 0.7, f"Mismatched preferences should produce low confidence, got {confidence}"


def test_energy_extreme_difference():
    """Test confidence when energy difference is maximum."""
    songs = [{
        'id': 1,
        'title': 'Low Energy Song',
        'artist': 'Test',
        'genre': 'ambient',
        'mood': 'peaceful',
        'energy': 0.1,
        'tempo_bpm': 60,
        'valence': 0.5,
        'danceability': 0.3,
        'acousticness': 0.9
    }]
    
    # User wants maximum energy
    user_prefs = {'genre': 'ambient', 'mood': 'peaceful', 'energy': 1.0}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=1, strategy=strategy)
    song, score, confidence, _ = recommendations[0]
    
    # Despite genre and mood match, huge energy diff should lower confidence
    assert confidence < 0.85, f"Large energy mismatch should lower confidence, got {confidence}"


def test_nonexistent_genre_and_mood():
    """Test when user wants genre/mood not in dataset."""
    songs = make_test_songs()
    user_prefs = {'genre': 'reggaeton', 'mood': 'ecstatic', 'energy': 0.5}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy)
    
    # Should still return recommendations, but all with low confidence
    assert len(recommendations) == 4, "Should return recommendations even with no matches"
    for song, score, confidence, _ in recommendations:
        assert confidence < 0.6, f"No genre/mood matches should have low confidence, got {confidence}"


def test_empty_song_list():
    """Test that empty song list returns empty recommendations."""
    songs = []
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=5, strategy=strategy)
    
    assert len(recommendations) == 0, "Empty song list should return no recommendations"


def test_k_larger_than_dataset():
    """Test requesting more recommendations than available songs."""
    songs = make_test_songs()  # Only 4 songs
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()
    
    recommendations = recommend_songs(user_prefs, songs, k=10, strategy=strategy)
    
    assert len(recommendations) == 4, f"Should return only available songs, got {len(recommendations)}"


def make_diversity_test_songs():
    """Create songs to force duplicate-artist and duplicate-genre penalties."""
    return [
        {
            'id': 1,
            'title': 'Pop Hit 1',
            'artist': 'Repeat Artist',
            'genre': 'pop',
            'mood': 'happy',
            'energy': 0.80,
            'tempo_bpm': 120,
            'valence': 0.8,
            'danceability': 0.8,
            'acousticness': 0.2
        },
        {
            'id': 2,
            'title': 'Pop Hit 2',
            'artist': 'Repeat Artist',
            'genre': 'pop',
            'mood': 'happy',
            'energy': 0.79,
            'tempo_bpm': 122,
            'valence': 0.79,
            'danceability': 0.79,
            'acousticness': 0.21
        },
        {
            'id': 3,
            'title': 'Pop Hit 3',
            'artist': 'Repeat Artist',
            'genre': 'pop',
            'mood': 'happy',
            'energy': 0.78,
            'tempo_bpm': 121,
            'valence': 0.78,
            'danceability': 0.78,
            'acousticness': 0.22
        },
        {
            'id': 4,
            'title': 'Indie Alt',
            'artist': 'Different Artist',
            'genre': 'indie pop',
            'mood': 'happy',
            'energy': 0.77,
            'tempo_bpm': 119,
            'valence': 0.77,
            'danceability': 0.77,
            'acousticness': 0.23
        }
    ]


def test_diversity_penalty_changes_ranking_order():
    """Using diversity penalty should reduce duplicate-artist scores."""
    songs = make_diversity_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()

    baseline = recommend_songs(user_prefs, songs, k=3, strategy=strategy, use_diversity_penalty=False)
    with_penalty = recommend_songs(user_prefs, songs, k=3, strategy=strategy, use_diversity_penalty=True)

    # The first recommendation should be unchanged (no prior duplicates yet).
    assert with_penalty[0][1] == baseline[0][1]

    # Later duplicate-artist recommendations should have lower adjusted score.
    assert with_penalty[1][1] < baseline[1][1]
    assert with_penalty[2][1] < baseline[2][1]


def test_confidence_non_negative_with_diversity_penalty():
    """Confidence should stay within [0.0, 1.0] even when penalties reduce score."""
    songs = make_diversity_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()

    recommendations = recommend_songs(user_prefs, songs, k=4, strategy=strategy, use_diversity_penalty=True)

    for _, _, confidence, _ in recommendations:
        assert 0.0 <= confidence <= 1.0, f"Confidence out of bounds under penalty: {confidence}"


def test_k_zero_returns_empty_recommendations():
    """Requesting zero recommendations should return an empty list."""
    songs = make_test_songs()
    user_prefs = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8}
    strategy = BalancedStrategy()

    recommendations = recommend_songs(user_prefs, songs, k=0, strategy=strategy)

    assert recommendations == [], "k=0 should return an empty recommendation list"
