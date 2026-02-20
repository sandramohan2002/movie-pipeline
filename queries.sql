USE movie_pipeline;

--1.Movie with the highest average rating
SELECT m.title, AVG(r.rating) AS avg_rating FROM movies m JOIN ratings r ON m.movie_id=r.movie_id 
GROUP BY m.movie_id, m.title
ORDER BY avg_rating DESC LIMIT 1;

--2.Top 5 genres by average rating
SELECT g.genre, AVG(r.rating) AS avg_rating FROM genres g JOIN ratings r ON g.movie_id=r.movie_id
GROUP BY g.genre ORDER BY avg_rating DESC LIMIT 5;

--3.Director with the most movies
SELECT director, COUNT(*) AS movie_count FROM movies WHERE director IS NOT NULL AND director !='N/A'
GROUP BY director ORDER BY movie_count DESC LIMIT 1;

--4:Average rating per year
SELECT m.year, AVG(r.rating) AS avg_rating FROM movies m JOIN ratings r ON m.movie_id=r.movie_id
WHERE m.year IS NOT NULL
GROUP BY m.year ORDER BY m.year;


