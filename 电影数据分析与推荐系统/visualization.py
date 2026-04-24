import matplotlib.pyplot as plt
import re
import os

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

class Visualization:
    def __init__(self, movies, users):
        self.movies = movies
    
    def plot_rating_distribution(self):
        ratings = [m.rating for m in self.movies]
        plt.figure(figsize=(12, 6))
        plt.hist(ratings, bins=20, range=(0,10), edgecolor='black', alpha=0.7, color='#667eea')
        plt.title('电影评分分布', fontsize=16)
        plt.xlabel('评分', fontsize=14)
        plt.ylabel('电影数量', fontsize=14)
        plt.grid(axis='y', alpha=0.75, linestyle='--')
        os.makedirs('static', exist_ok=True)
        plt.savefig('static/rating_distribution.png', dpi=100, bbox_inches='tight')
        plt.close()
    
    def plot_genre_preference(self):
        genre_counts = {}
        for movie in self.movies:
            if movie.genres:
                genres = re.split('[\\s/]+', movie.genres)
                for g in genres:
                    if g:
                        genre_counts[g] = genre_counts.get(g, 0) + 1
        if genre_counts:
            sorted_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)
            genres, counts = zip(*sorted_genres)
            plt.figure(figsize=(14, 6))
            bars = plt.bar(genres, counts, alpha=0.7, color='#764ba2')
            plt.title('电影类型分布', fontsize=16)
            plt.xlabel('类型', fontsize=14)
            plt.ylabel('电影数量', fontsize=14)
            plt.xticks(rotation=45, ha='right')
            for bar in bars:
                plt.text(bar.get_x()+bar.get_width()/2., bar.get_height()+0.5,
                         f'{int(bar.get_height())}', ha='center', va='bottom')
            plt.tight_layout()
            plt.savefig('static/genre_preference.png', dpi=100, bbox_inches='tight')
            plt.close()