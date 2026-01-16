"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- recommend_songs
- ScoringStrategy classes (EnergyFocusedStrategy, GenreFirstStrategy, MoodFirstStrategy, BalancedStrategy)
"""

import logging
import os
from pathlib import Path
from recommender import (
	load_songs, 
	recommend_songs,
	BalancedStrategy
)

# Create logs directory if it doesn't exist
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
	level=logging.INFO,
	format='[%(asctime)s] %(levelname)s: %(message)s',
	datefmt='%Y-%m-%d %H:%M:%S',
	handlers=[
		logging.FileHandler('logs/recommender.log'),
		logging.StreamHandler()
	]
)

logger = logging.getLogger(__name__)

try:
	from tabulate import tabulate
	HAS_TABULATE = True
except ImportError:
	HAS_TABULATE = False


def print_recommendations_table(recommendations, title="Recommendations"):
	"""
	Display recommendations in a formatted table using tabulate.
	
	Args:
		recommendations: List of (song, score, confidence, explanation) tuples
		title: Title for the table
	"""
	if not recommendations:
		print("No recommendations found.")
		return
	
	# Prepare table data
	table_data = []
	for i, rec in enumerate(recommendations, 1):
		song, score, confidence, explanation = rec
		table_data.append([
			i,
			song['title'],
			song['artist'],
			song['genre'],
			f"{score:.2f}",
			f"{confidence:.2f}",
			explanation
		])
	
	headers = ["#", "Title", "Artist", "Genre", "Score", "Confidence", "Reason"]
	
	print(f"\n{title}")
	print(tabulate(table_data, headers=headers, tablefmt="grid"))



def main() -> None:
    logger.info("="*80)
    logger.info("MUSIC RECOMMENDER WITH CONFIDENCE SCORING - Starting application")
    logger.info("="*80)
    
    songs = load_songs("data/songs.csv")

    # Use Balanced strategy for testing
    strategy = BalancedStrategy()

    # Define 2 user profiles to test
    user_profiles = {
        "High-Energy Pop Fan": {
            "genre": "pop",
            "mood": "happy",
            "energy": 0.8
        },
        "Chill Lofi Listener": {
            "genre": "lofi",
            "mood": "chill",
            "energy": 0.4
        }
    }

    print("\n" + "="*80)
    print("MUSIC RECOMMENDER WITH CONFIDENCE SCORING")
    print("="*80)
    print(f"\nStrategy: {strategy.get_name()}")
    print(f"Loaded {len(songs)} songs\n")

    # Test each user profile
    all_confidences = []
    for profile_name, user_prefs in user_profiles.items():
        logger.info(f"Testing profile: {profile_name}")
        
        print("\n" + "="*80)
        print(f"USER PROFILE: {profile_name}")
        print("="*80)
        print(f"Preferences: Genre={user_prefs['genre']}, Mood={user_prefs['mood']}, Energy={user_prefs['energy']}")
        
        # Get top 10 recommendations
        recommendations = recommend_songs(user_prefs, songs, k=10, strategy=strategy)
        print_recommendations_table(recommendations, f"Top 10 Recommendations")
        
        # Collect confidence scores and log per-profile stats
        profile_confidences = []
        for song, score, confidence, _ in recommendations:
            profile_confidences.append(confidence)
            all_confidences.append(confidence)
        
        # Log per-profile statistics
        if profile_confidences:
            profile_avg = sum(profile_confidences) / len(profile_confidences)
            profile_min = min(profile_confidences)
            profile_max = max(profile_confidences)
            profile_low_count = sum(1 for c in profile_confidences if c < 0.6)
            
            logger.info(f"{profile_name} - Stats: Avg confidence={profile_avg:.2f}, Min={profile_min:.2f}, Max={profile_max:.2f}, Low confidence count={profile_low_count}")
            
            # Print per-profile summary
            print("\n" + "-"*80)
            print(f"{profile_name} - PROFILE SUMMARY")
            print("-"*80)
            print(f"Average confidence: {profile_avg:.2f}")
            print(f"Min confidence: {profile_min:.2f}")
            print(f"Max confidence: {profile_max:.2f}")
            print(f"Low confidence recommendations (<0.6): {profile_low_count}")
            print("-"*80)
    
    # Log summary statistics
    if all_confidences:
        avg_confidence = sum(all_confidences) / len(all_confidences)
        min_confidence = min(all_confidences)
        max_confidence = max(all_confidences)
        low_confidence_count = sum(1 for c in all_confidences if c < 0.6)
        
        logger.info(f"\nSUMMARY STATISTICS:")
        logger.info(f"Total recommendations: {len(all_confidences)}")
        logger.info(f"Average confidence: {avg_confidence:.2f}")
        logger.info(f"Min confidence: {min_confidence:.2f}")
        logger.info(f"Max confidence: {max_confidence:.2f}")
        logger.info(f"Low confidence recommendations (<0.6): {low_confidence_count}")
        logger.info("Application completed successfully")
        
        print("\n" + "="*80)
        print("SUMMARY STATISTICS")
        print("="*80)
        print(f"Total recommendations: {len(all_confidences)}")
        print(f"Average confidence: {avg_confidence:.2f}")
        print(f"Min confidence: {min_confidence:.2f}")
        print(f"Max confidence: {max_confidence:.2f}")
        print(f"Low confidence recommendations (<0.6): {low_confidence_count}")


if __name__ == "__main__":
    main()
