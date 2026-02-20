## Movie ETL pipeline

## Brief Overview about the assignment

The goal was to take movie and rating data from two CSV files,fetch additional movie details from an external API (OMDb),and store everything in a MySQL database in a clean and structured way.

The pipeline does 3 things:

1. Extract—Reads data from movies.csv and ratings.csv,and calls the OMDb API to get extra details like director, plot, and IMDb rating.

2. Transform—Cleans the data, converts timestamps into readable dates, and splits genres into a separate table.

3. Load-Saves all the cleaned and enriched data into a MySQL database across 3 tables: movies, genres, and ratings.

The entire pipeline is written in Python and can be run with a single command: python etl.py


## How to Set Up and Run the Project

Step 1: Install python and mysql
Step 2: Install required python libraries using pip command:
        'pip install pandas sqlalchemy pymysql requests'
Step 3: Open MySQL Workbench, create a database "movie_pipeline", then run the schema.sql file 
        to create the tables(movies, genres, ratings).
Step 4: Get Your OMDb API Key from: http://www.omdbapi.com/apikey.aspx and generate the secret key
Step 5: Add the database credentials and api key to etl.py 
Step 6: Run the Pipeline using 'python etl.py'
Step 7: Open queries.sql in MySQL Workbench and execute it to see the analytical results

## Design Choices and Assumptions

DESIGN CHOICES:

1. Genres are stored in a separate table instead of one combined string like "Action|Comedy|Drama". This makes it easier to search movies by genre and perform analysis like average rating per genre.
2. The pipeline can be run multiple times without creating duplicate data. Existing movie records   are updated if they already exist,and genres and ratings are refreshed each time.
3. A 0.3 second pause is added between each API call to avoid hitting OMDb's daily request limit.
4. The timestamp column in ratings is converted into a readable datetime format to make time-based queries easier to write.

ASSUMPTIONS:

1. Movie titles in the CSV include the year in brackets like "Toy Story(1995)".I assumed the OMDb API works better with just the clean title "Toy Story", so I strip the year out before calling the API.
2. The free OMDb API allows only 1000 requests per day and the dataset has more than 9000 movies, API data is fetched only for the first 50 movies. The rest are stored with NULL values.

## Brief discussion of Challenges 

1. Movie titles didn’t match with OMDb API,dataset had movie names like Toy Story(1995),and  searching with the same name sometimes gave no result.So,I removed the year from the title before making the API call.
2. A few movies returned no results from OMDb.This was causing my script to crash in the middle of running.I fixed this by adding a try-except block so that if a movie is not found,it just saves empty values and moves on to the next movie.
3. The ratings.csv file had a column called timestamp but the values were something like 964982703 which made no sense to me at first. After some research I learned it is called a Unix timestamp and counts seconds from January 1 1970. I used pandas to_datetime() to convert it into a normal date and time format.