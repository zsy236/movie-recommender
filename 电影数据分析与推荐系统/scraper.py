import requests
import time
import re
from models import Movie

class DoubanScraper:
    """
    使用 TMDB API 获取电影数据（原项目名保留，实际实现改为 TMDB）
    """
    def __init__(self, api_key=None):
        # 如果你有自己的 TMDB API Key，请填写在这里
        if api_key is None:
            # 这是一个占位 Key，无法使用，请替换为你自己的 Key
            self.api_key = "6ef17aa8cf63e9bbce1292b3aeaac690"   # 这里改成你的真实 Key
            print("警告：请将 scraper.py 中的 api_key 替换为你自己的 TMDB API Key")
        else:
            self.api_key = api_key
        self.base_url = "https://api.themoviedb.org/3"
        self.image_base = "https://image.tmdb.org/t/p/w200"

    def _request(self, endpoint, params=None):
        """发送 TMDB API 请求"""
        if params is None:
            params = {}
        params['api_key'] = self.api_key
        url = f"{self.base_url}/{endpoint}"
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"TMDB API 请求失败: {e}")
            return None

    def _get_movie_details(self, movie_id):
        """获取电影详细信息（包括类型、导演、演员）"""
        details = self._request(f"movie/{movie_id}")
        if not details:
            return None, None, None

        genres = [g['name'] for g in details.get('genres', [])]
        genres_str = '/'.join(genres) if genres else "未知"

        credits = self._request(f"movie/{movie_id}/credits")
        director = ""
        actors = []
        if credits:
            for crew in credits.get('crew', []):
                if crew.get('job') == 'Director':
                    director = crew.get('name', '')
                    break
            for cast in credits.get('cast', [])[:3]:
                actors.append(cast.get('name', ''))
        actors_str = ', '.join(actors) if actors else "未知"

        return genres_str, director, actors_str

    def get_movies(self, count=250):
        """获取 TMDB Top Rated 电影，最多 count 部"""
        movies = []
        page = 1
        per_page = 20

        while len(movies) < count and page <= 20:
            print(f"正在获取 TMDB Top Rated 第 {page} 页...")
            data = self._request("movie/top_rated", {'page': page})
            if not data or 'results' not in data:
                print(f"第 {page} 页获取失败，终止爬取")
                break

            results = data['results']
            if not results:
                break

            for item in results:
                if len(movies) >= count:
                    break

                movie_id = item['id']
                title = item['title']
                rating = item['vote_average']
                year = item.get('release_date', '')[:4] if item.get('release_date') else ''

                genres_str, director, actors_str = self._get_movie_details(movie_id)
                time.sleep(0.2)

                movie = Movie(
                    movie_id=str(movie_id),
                    title=title,
                    rating=rating,
                    genres=genres_str,
                    director=director,
                    actors=actors_str,
                    year=year,
                    description=item.get('overview', '')
                )
                movies.append(movie)
                print(f"✓ 添加电影: {title} ({rating}分) - {genres_str}")

            page += 1
            time.sleep(0.5)

        if not movies:
            print("TMDB 未能获取到数据，使用模拟数据")
            return self.get_mock_movies(count)

        print(f"共获取 {len(movies)} 部电影")
        return movies

    def get_mock_movies(self, count=250):
        """生成模拟电影数据（备用）"""
        genres_list = ["剧情", "爱情", "动作", "科幻", "喜剧", "悬疑", "犯罪", "动画", "纪录片"]
        movies = []
        for i in range(1, count+1):
            movie_id = str(1000000 + i)
            title = f"模拟电影{i}"
            rating = round(7.0 + (i % 3), 1)
            genres = genres_list[i % len(genres_list)]
            director = f"导演{i}"
            actors = f"演员{i},演员{i+1}"
            year = str(2000 + (i % 20))
            desc = f"模拟电影{i}的描述"
            movies.append(Movie(movie_id, title, rating, genres, director, actors, year, desc))
        return movies