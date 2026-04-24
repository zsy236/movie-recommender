from flask import Flask, render_template, request
from scraper import DoubanScraper
from models import User
from database import Database
from recommender import CollaborativeFilteringRecommender
from visualization import Visualization
import os

app = Flask(__name__)
db = Database()

# 检查并初始化数据
movies = []
users = []

if not db.get_movies():
    print("开始爬取电影数据...")
    scraper = DoubanScraper()
    movies = scraper.get_movies(250)
    print(f"爬取完成，共获取{len(movies)}部电影")
    
    print("开始存储电影数据到数据库...")
    for movie in movies:
        db.insert_movie(movie)
    print("存储电影完成")
    
    # 初始化用户和评分
    user1 = User(1, "用户1")
    user1.add_rating("1292052", 5.0)  # 肖申克的救赎
    user1.add_rating("1291546", 4.5)  # 霸王别姬
    user1.add_rating("1295644", 4.0)  # 阿甘正传
    
    user2 = User(2, "用户2")
    user2.add_rating("1292052", 4.5)  # 肖申克的救赎
    user2.add_rating("1291546", 5.0)  # 霸王别姬
    user2.add_rating("1296141", 4.5)  # 这个杀手不太冷
    
    users = [user1, user2]
    
    print("开始存储用户和评分到数据库...")
    for user in users:
        db.insert_user(user)
        for movie_id, rating in user.ratings.items():
            db.insert_rating(user.user_id, movie_id, rating)
    print("存储用户/评分完成")
else:
    # 从数据库加载电影
    print("从数据库加载电影数据...")
    movie_rows = db.get_movies()
    for row in movie_rows:
        from models import Movie
        movie = Movie(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])
        movies.append(movie)
    
    # 从数据库加载用户和评分
    print("从数据库加载用户和评分...")
    user_rows = db.get_users()
    rating_rows = db.get_ratings()
    user_dict = {}
    for uid, name in user_rows:
        user = User(uid, name)
        user_dict[uid] = user
        users.append(user)
    for uid, mid, rating in rating_rows:
        if uid in user_dict:
            user_dict[uid].add_rating(mid, rating)
    print(f"加载完成，共{len(movies)}部电影，{len(users)}个用户")

# 初始化推荐器和可视化
recommender = CollaborativeFilteringRecommender(movies, users)
visualization = Visualization(movies, users)

# 生成可视化图表（若不存在则生成）
if not os.path.exists('static/rating_distribution.png'):
    print("生成可视化图表...")
    os.makedirs('static', exist_ok=True)
    visualization.plot_rating_distribution()
    visualization.plot_genre_preference()
    print("图表生成完成")

@app.route('/')
def index():
    return render_template('index.html', movies=movies[:20])

@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    if request.method == 'POST':
        try:
            user_id = int(request.form['user_id'])
            recommendations = recommender.recommend(user_id, n=10)
            return render_template('recommend.html', recommendations=recommendations, user_id=user_id)
        except Exception as e:
            return render_template('recommend_form.html', error=str(e))
    return render_template('recommend_form.html')

@app.route('/visualization')
def show_visualization():
    return render_template('visualization.html')

if __name__ == '__main__':
    app.run(debug=True)