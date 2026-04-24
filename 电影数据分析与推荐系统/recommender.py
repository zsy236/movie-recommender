import numpy as np
from models import Recommender

class CollaborativeFilteringRecommender(Recommender):
    def __init__(self, movies, users):
        super().__init__(movies, users)
        self.movie_id_to_index = {movie.movie_id: i for i, movie in enumerate(movies)}
        self.user_id_to_index = {user.user_id: i for i, user in enumerate(users)}
        self.rating_matrix = self._build_rating_matrix()
    
    def _build_rating_matrix(self):
        n_users = len(self.users)
        n_movies = len(self.movies)
        matrix = np.zeros((n_users, n_movies))
        
        for i, user in enumerate(self.users):
            for movie_id, rating in user.ratings.items():
                if movie_id in self.movie_id_to_index:
                    j = self.movie_id_to_index[movie_id]
                    matrix[i, j] = rating
        return matrix
    
    def _cosine_similarity(self, vec1, vec2):
        dot_product = np.dot(vec1, vec2)
        norm_vec1 = np.linalg.norm(vec1)
        norm_vec2 = np.linalg.norm(vec2)
        if norm_vec1 == 0 or norm_vec2 == 0:
            return 0
        return dot_product / (norm_vec1 * norm_vec2)
    
    def recommend(self, user_id, n=10):
        if user_id not in self.user_id_to_index:
            return []
        
        user_idx = self.user_id_to_index[user_id]
        user_ratings = self.rating_matrix[user_idx]
        
        # 计算与其他用户的相似度
        similarities = []
        for i in range(len(self.users)):
            if i != user_idx:
                sim = self._cosine_similarity(user_ratings, self.rating_matrix[i])
                similarities.append((i, sim))
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # 预测未评分电影的评分
        predictions = {}
        for movie_idx in range(len(self.movies)):
            if user_ratings[movie_idx] == 0:
                numerator, denominator = 0.0, 0.0
                for sim_user_idx, sim in similarities[:10]:  # 取最相似的10个用户
                    if self.rating_matrix[sim_user_idx, movie_idx] > 0:
                        numerator += sim * self.rating_matrix[sim_user_idx, movie_idx]
                        denominator += sim
                if denominator > 0:
                    predictions[movie_idx] = numerator / denominator
        
        # 排序并返回推荐电影
        sorted_pred = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        recommendations = []
        for movie_idx, score in sorted_pred[:n]:
            movie_id = list(self.movie_id_to_index.keys())[movie_idx]
            for movie in self.movies:
                if movie.movie_id == movie_id:
                    recommendations.append((movie, score))
                    break
        return recommendations