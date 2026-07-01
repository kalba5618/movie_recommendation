"""
Movie Recommendation Algorithm
Works with the official IMDb non-commercial datasets:
- title.basics.tsv.gz
- title.ratings.tsv.gz

Run with sample data:
    python main.py --sample

Run with IMDb files:
    python main.py --basics data/title.basics.tsv.gz --ratings data/title.ratings.tsv.gz
"""

import argparse
import csv
import gzip
import heapq
import math
import time
from typing import Dict, Iterable, List, Tuple

Movie = Dict[str, object]
Profile = Dict[str, object]

WEIGHTS = {
    "genre": 0.45,
    "rating": 0.30,
    "year": 0.15,
    "popularity": 0.10,
    "seen_penalty": -1.00,
}


def parse_genres(text: str) -> List[str]:
    """Convert IMDb genre text like 'Action,Drama' into a list."""
    if not text or text == "\\N":
        return []
    return [g.strip() for g in text.split(",") if g.strip()]


def movie_score(movie: Movie, profile: Profile) -> float:
    """Return a weighted recommendation score for one movie.

    Higher score means the movie is a better match for the user's preferences.
    """
    score = 0.0

    # 1. Genre similarity using Jaccard similarity.
    movie_genres = set(movie.get("genres", []))
    preferred_genres = set(profile.get("genres", []))
    if movie_genres or preferred_genres:
        overlap = len(movie_genres & preferred_genres)
        union = len(movie_genres | preferred_genres)
        score += WEIGHTS["genre"] * (overlap / union)

    # 2. Rating score normalized from 0-10 into 0-1.
    score += WEIGHTS["rating"] * (float(movie.get("rating", 0.0)) / 10.0)

    # 3. Year closeness. Movies closer to the preferred year receive more points.
    preferred_year = int(profile.get("year", 2020))
    year = int(movie.get("year", preferred_year))
    year_score = max(0.0, 1.0 - abs(year - preferred_year) / 50.0)
    score += WEIGHTS["year"] * year_score

    # 4. Popularity score using log scale so vote counts do not dominate too much.
    votes = int(movie.get("votes", 0))
    popularity_score = min(1.0, math.log10(max(votes, 1)) / 6.0)
    score += WEIGHTS["popularity"] * popularity_score

    # 5. Do not recommend movies already watched.
    if movie.get("title") in set(profile.get("seen", [])):
        score += WEIGHTS["seen_penalty"]

    return round(score, 4)


def recommend(movies: Iterable[Movie], profile: Profile, k: int = 10) -> List[Tuple[float, str, int, float, List[str]]]:
    """Return top-k movie recommendations using a min-heap.

    Time complexity: O(n log k), where n is number of movies and k is number
    of recommendations requested.
    Space complexity: O(k), not counting the input dataset.
    """
    heap: List[Tuple[float, str, int, float, List[str]]] = []

    for movie in movies:
        score = movie_score(movie, profile)
        item = (
            score,
            str(movie["title"]),
            int(movie["year"]),
            float(movie["rating"]),
            list(movie["genres"]),
        )

        # Keep only the best k movies in the heap.
        if len(heap) < k:
            heapq.heappush(heap, item)
        elif score > heap[0][0]:
            heapq.heapreplace(heap, item)

    return sorted(heap, reverse=True)


def load_ratings(path: str) -> Dict[str, Tuple[float, int]]:
    """Load IMDb ratings into a hash table keyed by tconst."""
    ratings: Dict[str, Tuple[float, int]] = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            ratings[row["tconst"]] = (float(row["averageRating"]), int(row["numVotes"]))
    return ratings


def load_imdb_movies(basics_path: str, ratings_path: str, min_votes: int = 25000, limit: int | None = None) -> List[Movie]:
    """Load and join IMDb basics + ratings data.

    Only full-length movie rows with enough votes are kept so the results are meaningful.
    """
    ratings = load_ratings(ratings_path)
    movies: List[Movie] = []

    with gzip.open(basics_path, "rt", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            if row["titleType"] != "movie":
                continue
            if row["startYear"] == "\\N" or row["tconst"] not in ratings:
                continue

            rating, votes = ratings[row["tconst"]]
            if votes < min_votes:
                continue

            movies.append({
                "id": row["tconst"],
                "title": row["primaryTitle"],
                "year": int(row["startYear"]),
                "genres": parse_genres(row["genres"]),
                "rating": rating,
                "votes": votes,
            })

            if limit is not None and len(movies) >= limit:
                break

    return movies


def sample_movies() -> List[Movie]:
    """Small sample dataset used when IMDb files are not available."""
    return [
        {"title": "Top Gun: Maverick", "year": 2022, "genres": ["Action", "Drama"], "rating": 8.2, "votes": 750000},
        {"title": "Avengers: Endgame", "year": 2019, "genres": ["Action", "Adventure", "Drama"], "rating": 8.4, "votes": 1300000},
        {"title": "The Dark Knight", "year": 2008, "genres": ["Action", "Crime", "Drama"], "rating": 9.0, "votes": 2900000},
        {"title": "Interstellar", "year": 2014, "genres": ["Adventure", "Drama", "Sci-Fi"], "rating": 8.7, "votes": 2200000},
        {"title": "Toy Story", "year": 1995, "genres": ["Animation", "Adventure", "Comedy"], "rating": 8.3, "votes": 1100000},
        {"title": "Finding Nemo", "year": 2003, "genres": ["Animation", "Adventure", "Comedy"], "rating": 8.2, "votes": 1150000},
        {"title": "The Notebook", "year": 2004, "genres": ["Drama", "Romance"], "rating": 7.8, "votes": 640000},
        {"title": "John Wick: Chapter 4", "year": 2023, "genres": ["Action", "Crime", "Thriller"], "rating": 7.7, "votes": 370000},
    ]


def print_results(results: List[Tuple[float, str, int, float, List[str]]]) -> None:
    for rank, (score, title, year, rating, genres) in enumerate(results, start=1):
        print(f"{rank:>2}. {title:<30} Year: {year}  Rating: {rating:<4}  Score: {score}  Genres: {', '.join(genres)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Run with a small built-in sample dataset")
    parser.add_argument("--basics", help="Path to IMDb title.basics.tsv.gz")
    parser.add_argument("--ratings", help="Path to IMDb title.ratings.tsv.gz")
    parser.add_argument("--min-votes", type=int, default=25000)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()

    profile: Profile = {
        "genres": ["Romance", "Drama"],
        "year": 2020,
        "seen": ["The Notebook"],
    }

    start = time.perf_counter()

    if args.sample:
        movies = sample_movies()
    else:
        if not args.basics or not args.ratings:
            raise SystemExit("Use --sample or provide --basics and --ratings paths.")
        movies = load_imdb_movies(args.basics, args.ratings, min_votes=args.min_votes, limit=args.limit)

    results = recommend(movies, profile, k=args.top)
    elapsed_ms = (time.perf_counter() - start) * 1000

    print("Movie Recommendation Results")
    print("User profile:", profile)
    print(f"Movies processed: {len(movies)}")
    print(f"Execution time: {elapsed_ms:.4f} ms")
    print()
    print_results(results)


if __name__ == "__main__":
    main()
