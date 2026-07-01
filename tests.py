from main import recommend

movies = [
    {"title":"Galaxy Run", "genres":["Sci-Fi","Action"], "rating":8.8, "year":2021, "actors":["A. Star"]},
    {"title":"Love in Rome", "genres":["Romance","Drama"], "rating":7.9, "year":2018, "actors":["B. Heart"]},
    {"title":"Haunted Bay", "genres":["Horror"], "rating":8.1, "year":2020, "actors":["C. Night"]},
    {"title":"Space Detective", "genres":["Sci-Fi","Mystery"], "rating":8.4, "year":2022, "actors":["A. Star"]},
    {"title":"Old Western", "genres":["Western"], "rating":9.0, "year":1960, "actors":["D. West"]},
]

def test_sci_fi_user():
    profile = {"genres":["Sci-Fi","Action"], "year":2021, "actors":["A. Star"], "seen":[]}
    result = recommend(movies, profile, 2)
    assert result[0][1] == "Galaxy Run"
    assert result[1][1] == "Space Detective"

def test_seen_movie_penalty():
    profile = {"genres":["Sci-Fi","Action"], "year":2021, "actors":["A. Star"], "seen":["Galaxy Run"]}
    result = recommend(movies, profile, 1)
    assert result[0][1] == "Space Detective"

def test_horror_user():
    profile = {"genres":["Horror"], "year":2020, "actors":["C. Night"], "seen":[]}
    result = recommend(movies, profile, 1)
    assert result[0][1] == "Haunted Bay"

if __name__ == "__main__":
    test_sci_fi_user()
    test_seen_movie_penalty()
    test_horror_user()
    print("All tests passed.")
