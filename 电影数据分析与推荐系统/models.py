class Movie:
    def __init__(self, movie_id, title, rating, genres, director, actors, year, description):
        self.movie_id = movie_id
        self.title = title
        self.rating = rating
        self.genres = genres
        self.director = director
        self.actors = actors
        self.year = year
        self.description = description

class User:
    def __init__(self, user_id, name):
        self.user_id = user_id
        self.name = name
        self.ratings = {}
    
    def add_rating(self, movie_id, rating):
        self.ratings[movie_id] = rating

class Recommender:
    def __init__(self, movies, users):
        self.movies = movies
        self.users = users
    
    def recommend(self, user_id, n=10):
        pass  # 由子类实现