create database movie_pipeline;
USE movie_pipeline;

CREATE TABLE IF NOT EXISTS movies(
    movie_id    INT PRIMARY KEY,
    title       VARCHAR(500) NOT NULL,
    year        INT,
    director    VARCHAR(255),
    plot        TEXT,
    box_office  VARCHAR(100),
    imdb_rating VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS genres(
    id       INT AUTO_INCREMENT PRIMARY KEY,
    movie_id INT,
    genre    VARCHAR(100),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);

CREATE TABLE IF NOT EXISTS ratings(
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT,
    movie_id   INT,
    rating     FLOAT,
    rated_at   DATETIME,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);


