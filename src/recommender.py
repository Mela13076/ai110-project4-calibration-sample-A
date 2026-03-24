import csv
import logging
from abc import ABC, abstractmethod

# Configure logger for this module
logger = logging.getLogger(__name__)


def load_songs(filename):
	"""
	Reads a CSV file of songs and returns a list of dictionaries.
	Converts numerical fields to float or int for later math operations.
	"""
	songs = []
	with open(filename, newline='', encoding='utf-8') as csvfile:
		reader = csv.DictReader(csvfile)
		for row in reader:
			song = {
				'id': int(row['id']),
				'title': row['title'],
				'artist': row['artist'],
				'genre': row['genre'],
				'mood': row['mood'],
				'energy': float(row['energy']),
				'tempo_bpm': int(row['tempo_bpm']),
				'valence': float(row['valence']),
				'danceability': float(row['danceability']),
				'acousticness': float(row['acousticness'])
			}
			songs.append(song)
	logger.info(f"Successfully loaded {len(songs)} songs from {filename}")
	return songs


class ScoringStrategy(ABC):
	"""Abstract base class for different scoring strategies."""
	
	@abstractmethod
	def score_song(self, song, user_prefs):
		"""Score a song based on user preferences."""
		pass
	
	@abstractmethod
	def get_name(self):
		"""Return the name of this strategy."""
		pass
	
	@abstractmethod
	def max_score(self):
		"""Return the maximum possible score for this strategy."""
		pass


class EnergyFocusedStrategy(ScoringStrategy):
	"""Prioritizes energy matching (current implementation)."""
	
	def score_song(self, song, user_prefs):
		"""
		Score: Energy heavily weighted (+0 to 3.0), genre match (+1.0), mood disabled
		"""
		score = 0.0
		
		# Genre match: +1.0
		if song['genre'] == user_prefs['genre']:
			score += 1.0
		
		# Energy similarity: +0 to 3.0
		energy_diff = abs(song['energy'] - user_prefs['energy'])
		energy_score = max(0, 3.0 - (energy_diff * 3.0))
		score += energy_score
		
		return score
	
	def get_name(self):
		return "Energy-Focused"
	
	def max_score(self):
		return 4.0  # 1.0 (genre) + 3.0 (max energy)


class GenreFirstStrategy(ScoringStrategy):
	"""Prioritizes genre matching above all else."""
	
	def score_song(self, song, user_prefs):
		"""
		Score: Genre match (+3.0), mood match (+1.0), energy similarity (+0 to 1.0)
		"""
		score = 0.0
		
		# Genre match: +3.0 (highest priority)
		if song['genre'] == user_prefs['genre']:
			score += 3.0
		
		# Mood match: +1.0
		if song['mood'] == user_prefs['mood']:
			score += 1.0
		
		# Energy similarity: +0 to 1.0 (lower importance)
		energy_diff = abs(song['energy'] - user_prefs['energy'])
		energy_score = max(0, 1.0 - (energy_diff * 1.0))
		score += energy_score
		
		return score
	
	def get_name(self):
		return "Genre-First"
	
	def max_score(self):
		return 5.0  # 3.0 (genre) + 1.0 (mood) + 1.0 (max energy)


class MoodFirstStrategy(ScoringStrategy):
	"""Prioritizes mood and emotional context."""
	
	def score_song(self, song, user_prefs):
		"""
		Score: Mood match (+2.5), energy similarity (+0 to 2.0), genre match (+1.0)
		"""
		score = 0.0
		
		# Mood match: +2.5 (highest priority)
		if song['mood'] == user_prefs['mood']:
			score += 2.5
		
		# Energy similarity: +0 to 2.0
		energy_diff = abs(song['energy'] - user_prefs['energy'])
		energy_score = max(0, 2.0 - (energy_diff * 2.0))
		score += energy_score
		
		# Genre match: +1.0
		if song['genre'] == user_prefs['genre']:
			score += 1.0
		
		return score
	
	def get_name(self):
		return "Mood-First"
	
	def max_score(self):
		return 5.5  # 2.5 (mood) + 2.0 (max energy) + 1.0 (genre)


class BalancedStrategy(ScoringStrategy):
	"""Equally weights all three factors."""
	
	def score_song(self, song, user_prefs):
		"""
		Score: Genre match (+1.0), mood match (+1.0), energy similarity (+0 to 1.0)
		All weighted equally.
		"""
		score = 0.0
		
		# Genre match: +1.0
		if song['genre'] == user_prefs['genre']:
			score += 1.0
		
		# Mood match: +1.0
		if song['mood'] == user_prefs['mood']:
			score += 1.0
		
		# Energy similarity: +0 to 1.0
		energy_diff = abs(song['energy'] - user_prefs['energy'])
		energy_score = max(0, 1.0 - (energy_diff * 1.0))
		score += energy_score
		
		return score
	
	def get_name(self):
		return "Balanced"
	
	def max_score(self):
		return 3.0  # 1.0 (genre) + 1.0 (mood) + 1.0 (max energy)


def calculate_confidence(score, song, user_prefs, strategy):
	"""
	Calculate confidence score (0.0 to 1.0) for a recommendation.
	
	Args:
		score: Raw score from the scoring strategy
		song: Song dictionary
		user_prefs: User preferences dictionary
		strategy: ScoringStrategy instance
	
	Returns:
		float: Confidence score between 0.0 and 1.0
	"""
	# Base confidence from normalized score
	max_possible = strategy.max_score()
	base_confidence = min(max(score / max_possible, 0.0), 1.0) if max_possible > 0 else 0.0
	
	# Boost confidence for exact matches
	exact_matches = 0
	if song['genre'] == user_prefs['genre']:
		exact_matches += 1
	if song['mood'] == user_prefs['mood']:
		exact_matches += 1
	
	# Boost for close energy match
	energy_diff = abs(song['energy'] - user_prefs['energy'])
	if energy_diff < 0.15:
		exact_matches += 1
	elif energy_diff < 0.3:
		exact_matches += 0.5
	
	# Apply confidence boost based on matches (up to +0.2)
	confidence_boost = min(exact_matches * 0.07, 0.2)
	final_confidence = min(base_confidence + confidence_boost, 1.0)
	
	return final_confidence


def score_song(song, user_prefs, strategy=None):
	
	"""
	Score a song based on user preferences using the specified strategy.
	Defaults to Energy-Focused if no strategy provided.
	"""
	if strategy is None:
		strategy = EnergyFocusedStrategy()
	return strategy.score_song(song, user_prefs)


def recommend_songs(user_prefs, songs, k, strategy=None, use_diversity_penalty=False):
	"""
	Score all songs and return top k recommendations sorted by score (highest first).
	Returns list of tuples: (song, score, confidence, explanation)
	
	Args:
		user_prefs: User preference dictionary
		songs: List of song dictionaries
		k: Number of recommendations to return
		strategy: ScoringStrategy instance (defaults to EnergyFocusedStrategy)
		use_diversity_penalty: If True, penalize songs from artists/genres already in recommendations
	"""
	if strategy is None:
		strategy = EnergyFocusedStrategy()
	
	logger.info(f"Processing recommendation request: genre={user_prefs.get('genre')}, mood={user_prefs.get('mood')}, energy={user_prefs.get('energy')}, strategy={strategy.get_name()}")
	
	def get_explanation(song, score, penalty_applied=False):
		"""Generate explanation for this recommendation."""
		reasons = []
		
		if song['genre'] == user_prefs['genre']:
			reasons.append(f"Matches your {song['genre']} preference")
		
		if song['mood'] == user_prefs['mood']:
			reasons.append(f"Has the {song['mood']} mood you want")
		
		energy_diff = abs(song['energy'] - user_prefs['energy'])
		if energy_diff < 0.2:
			reasons.append("Perfect energy match")
		elif energy_diff < 0.5:
			reasons.append("Close energy match")
	
		
		return " • ".join(reasons) if reasons else "Similar vibe"
	
	# First pass: score all songs
	scored_songs = [
		(song, strategy.score_song(song, user_prefs), False)
		for song in songs
	]
	
	# If diversity penalty is enabled, apply iterative selection
	if use_diversity_penalty:
		recommendations = []
		used_artists = set()
		used_genres = set()
		
		# Sort by initial score
		scored_songs_sorted = sorted(scored_songs, key=lambda x: x[1], reverse=True)
		
		# Greedily select songs, applying penalties
		for song, score, _ in scored_songs_sorted:
			if len(recommendations) >= k:
				break
			
			# Calculate diversity penalty
			penalty = 0.0
			penalty_applied = False
			
			# Penalize if artist already in recommendations
			if song['artist'] in used_artists:
				penalty -= 2.0  # Significant penalty for duplicate artists
				penalty_applied = True
			
			# Penalize if genre already appears twice in recommendations
			genre_count = sum(1 for rec_song, _, _, _ in recommendations if rec_song['genre'] == song['genre'])
			if genre_count >= 2:
				penalty -= 1.5  # Penalty for too many songs from same genre
				penalty_applied = True
			
			adjusted_score = score + penalty
			confidence = calculate_confidence(adjusted_score, song, user_prefs, strategy)
			explanation = get_explanation(song, adjusted_score, penalty_applied)
			
			# Log low confidence warnings
			if confidence < 0.6:
				logger.warning(f"Low confidence ({confidence:.2f}) for recommendation: {song['title']} by {song['artist']}")
			
			recommendations.append((song, adjusted_score, confidence, explanation))
			used_artists.add(song['artist'])
			used_genres.add(song['genre'])
		
		logger.info(f"Generated {len(recommendations)} recommendations with diversity penalty")
		return recommendations
	else:
		# Original behavior: just sort by score
		scored_songs_with_explanations = [
			(song, score, calculate_confidence(score, song, user_prefs, strategy), get_explanation(song, score, False))
			for song, score, _ in scored_songs
		]
		recommendations = sorted(scored_songs_with_explanations, key=lambda x: x[1], reverse=True)[:k]
		
		# Log low confidence warnings
		for song, score, confidence, _ in recommendations:
			if confidence < 0.6:
				logger.warning(f"Low confidence ({confidence:.2f}) for recommendation: {song['title']} by {song['artist']}")
		
		# Log summary
		avg_confidence = sum(rec[2] for rec in recommendations) / len(recommendations) if recommendations else 0
		logger.info(f"Generated {len(recommendations)} recommendations. Average confidence: {avg_confidence:.2f}")
		return recommendations