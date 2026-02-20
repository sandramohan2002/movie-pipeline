import pandas as pd
import requests
from sqlalchemy import create_engine, text
import time

#configuration details
MYSQL_USER     = "root"
MYSQL_PASSWORD = "root"   
MYSQL_HOST     = "localhost"
MYSQL_DB       = "movie_pipeline"
OMDB_API_KEY   = "654b9ed7" 

#connection to mysql
print("Connecting to MySQL")
engine=create_engine(f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:3310/{MYSQL_DB}")
print("Connected")

#Extracting-reading csv files
print("\nReading CSV files...")
movies_df  = pd.read_csv("movies.csv")
ratings_df = pd.read_csv("ratings.csv")
print(f"  {len(movies_df)} movies loaded")
print(f"  {len(ratings_df)} ratings loaded")

#Transform-cleaning movies data
print("\nCleaning movie data...")
movies_df["year"] = movies_df["title"].str.extract(r'\((\d{4})\)').astype(float)
movies_df["clean_title"] = movies_df["title"].str.replace(r'\s*\(\d{4}\)\s*$', '', regex=True).str.strip()
movies_df["genre_list"] = movies_df["genres"].str.split("|")

#Extracting-calling OMDb API for movie details
print("\nCalling OMDb API for movie details...")
# print("(This may take 1-2 minutes, please wait...)")

def get_movie_info(title, year=None):
    params = {"t": title, "apikey": OMDB_API_KEY}
    if year:
        params["y"] = int(year)
    try: 
        response=requests.get("http://www.omdbapi.com/", params=params, timeout=10)
        data=response.json()
        if data.get("Response")=="True":
            return {
                "director":data.get("Director"),
                "plot":data.get("Plot"),
                "box_office":data.get("BoxOffice"),
                "imdb_rating":data.get("imdbRating")
            }
    except:
        pass
    return {"director": None, "plot": None, "box_office": None, "imdb_rating": None}

MAX_MOVIES=50  #fetching only 50 movies
api_results=[]

for i, row in movies_df.head(MAX_MOVIES).iterrows():
    print(f"  [{i+1}/{MAX_MOVIES}] {row['clean_title']}")
    info = get_movie_info(row["clean_title"], row["year"])
    api_results.append(info)
    time.sleep(0.3)

# Fill rest with empty data
for _ in range(len(movies_df) - MAX_MOVIES):
    api_results.append({"director": None, "plot": None, "box_office": None, "imdb_rating": None})

movies_df["director"]    = [r["director"]    for r in api_results]
movies_df["plot"]        = [r["plot"]        for r in api_results]
movies_df["box_office"]  = [r["box_office"]  for r in api_results]
movies_df["imdb_rating"] = [r["imdb_rating"] for r in api_results]

#Transform-clean the ratings data
print("\nCleaning ratings data......")
ratings_df["rated_at"]=pd.to_datetime(ratings_df["timestamp"],unit="s")
ratings_df=ratings_df.drop(columns=["timestamp"]) #deleting the timestamp column

#Load-save into mysql
print("\nSaving data into MySQL")
with engine.begin() as conn:

    print("Saving movies table.....")
    for _, row in movies_df.iterrows():
        conn.execute(text("""
            INSERT INTO movies (movie_id, title, year, director, plot, box_office, imdb_rating)
            VALUES (:movie_id, :title, :year, :director, :plot, :box_office, :imdb_rating)
            ON DUPLICATE KEY UPDATE title=VALUES(title), year=VALUES(year),
            director=VALUES(director), plot=VALUES(plot),
            box_office=VALUES(box_office), imdb_rating=VALUES(imdb_rating)
        """), {
            "movie_id":int(row["movieId"]),
            "title":row["clean_title"],
            "year":None if pd.isna(row["year"]) else int(row["year"]),
            "director":row["director"],
            "plot":row["plot"],
            "box_office":row["box_office"],
            "imdb_rating":row["imdb_rating"]
        })

    print("Saving genres table")
    conn.execute(text("DELETE FROM genres"))
    for _, row in movies_df.iterrows():
        if isinstance(row["genre_list"], list):
            for genre in row["genre_list"]:
                if genre and genre != "(no genres listed)":
                    conn.execute(text(
                        "INSERT INTO genres (movie_id, genre) VALUES (:movie_id, :genre)"
                    ), {"movie_id": int(row["movieId"]), "genre": genre})

    print("  Saving ratings table...")
    conn.execute(text("DELETE FROM ratings"))
    for _, row in ratings_df.iterrows():
        conn.execute(text("""
            INSERT INTO ratings (user_id, movie_id, rating, rated_at)
            VALUES (:user_id, :movie_id, :rating, :rated_at)
        """), {
            "user_id":int(row["userId"]),
            "movie_id":int(row["movieId"]),
            "rating":float(row["rating"]),
            "rated_at":row["rated_at"]
        })
print("\nDONE! All data is now in MySQL.")
print("Open MySQL Workbench and run your queries.sql file to see the answers!")