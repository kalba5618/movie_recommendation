# Movie Recommendation Algorithm

This project recommends movies using a weighted scoring algorithm. It supports both a small built-in sample dataset and the official IMDb non-commercial datasets.

## Dataset

To use real IMDb data, download:

- `title.basics.tsv.gz`
- `title.ratings.tsv.gz`

The script can download them automatically:

```bash
python download_imdb.py
```

## Run with Sample Data

```bash
python main.py --sample
```

## Run with IMDb Data

```bash
python main.py --basics data/title.basics.tsv.gz --ratings data/title.ratings.tsv.gz --min-votes 25000 --top 10
```

Optional: test with only part of the data first:

```bash
python main.py --basics data/title.basics.tsv.gz --ratings data/title.ratings.tsv.gz --limit 10000
```

## Algorithm

Each movie receives a weighted score based on:

- Genre similarity
- IMDb rating
- Closeness to preferred release year
- Popularity based on number of votes
- Penalty if the movie was already watched

The algorithm keeps only the top `k` movies using a min-heap.

## Complexity

For `n` movies and `k` recommendations:

- Time complexity: `O(n log k)`
- Extra space complexity: `O(k)` for the heap
- Dataset storage: `O(n)` if loaded into memory

## Release Tag

Final tag: `v1.0-final`
