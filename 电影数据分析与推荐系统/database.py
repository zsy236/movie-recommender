import sqlite3

class Database:
    def __init__(self, db_name='movie_recommender.db'):
        self.db_name = db_name
        self.create_tables()
    
    def create_tables(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # 电影表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id TEXT PRIMARY KEY,
            title TEXT,
            rating REAL,
            genres TEXT,
            director TEXT,
            actors TEXT,
            year TEXT,
            description TEXT
        )
        ''')
        
        # 用户表（允许指定id）
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT
        )
        ''')
        
        # 评分表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            user_id INTEGER,
            movie_id TEXT,
            rating REAL,
            PRIMARY KEY (user_id, movie_id),
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (movie_id) REFERENCES movies (id)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_movie(self, movie):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
        INSERT OR IGNORE INTO movies (id, title, rating, genres, director, actors, year, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (movie.movie_id, movie.title, movie.rating, movie.genres, movie.director, movie.actors, movie.year, movie.description))
        conn.commit()
        conn.close()
    
    def insert_user(self, user):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
        INSERT OR IGNORE INTO users (id, name)
        VALUES (?, ?)
        ''', (user.user_id, user.name))
        conn.commit()
        conn.close()
        return user.user_id
    
    def insert_rating(self, user_id, movie_id, rating):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
        INSERT OR REPLACE INTO ratings (user_id, movie_id, rating)
        VALUES (?, ?, ?)
        ''', (user_id, movie_id, rating))
        conn.commit()
        conn.close()
    
    def get_movies(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies')
        movies = cursor.fetchall()
        conn.close()
        return movies
    
    def get_users(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users')
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_ratings(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ratings')
        ratings = cursor.fetchall()
        conn.close()
        return ratings