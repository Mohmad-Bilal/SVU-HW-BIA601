
from typing import List, Dict, Tuple
from data_handler import DataHandler
from ga_engine import RecommendationGA


class RecommenderService:

    
    def __init__(self, data_handler: DataHandler):

        self.data_handler = data_handler
        self.recommendation_count = 5
        self.ga_population_size = 50
        self.ga_generations = 20
    
    def get_recommendations(
        self,
        user_id: int,
        top_k: int = 5
    ) -> Dict:

        # Validate user
        if not self.data_handler.validate_user_exists(user_id):
            return {
                'success': False,
                'error': f'User {user_id} not found',
                'recommendations': [],
                'user_id': int(user_id)
            }
        
        # Get user's behavior scores
        user_scores = self.data_handler.get_user_products_scores(user_id)
        
        # If user has no history, return random popular products
        if not user_scores:
            return self._get_default_recommendations(user_id, top_k)
        
        # Initialize GA recommender
        all_products = self.data_handler.get_all_product_ids()
        ga_recommender = RecommendationGA(
            all_product_ids=all_products,
            recommendation_count=top_k,
            population_size=self.ga_population_size,
            generations=self.ga_generations
        )
        
        # Get recommendations from GA
        recommended_ids = ga_recommender.get_recommendations(user_scores)
        
        # Format results with product details
        recommendations = []
        for rank, product_id in enumerate(recommended_ids, 1):
            product_info = self.data_handler.get_product_info(product_id)
            rating = self.data_handler.get_user_rating(user_id, product_id)
            score = user_scores.get(product_id, 0)
            
            recommendations.append({
                'rank': int(rank),
                'product_id': int(product_id),
                'category': str(product_info.get('category', 'N/A')),
                'price': int(product_info.get('price', 0)),
                'behavior_score': int(score),
                'user_rating': int(rating),
                'recommendation_reason': self._get_reason(score, rating)
            })
        
        # Get GA evolution statistics
        evolution_stats = ga_recommender.ga.get_evolution_stats()
        
        # User behavior summary
        user_summary = self.data_handler.get_user_behavior_summary(user_id)
        
        return {
            'success': True,
            'user_id': int(user_id),
            'total_interactions': int(user_summary.get('total_interactions', 0)),
            'recommendations': recommendations,
            'evolution_stats': {
                'final_best_fitness': float(evolution_stats[-1]['best_fitness']) if evolution_stats else 0,
                'generations': int(len(evolution_stats)),
                'total_fitness_sum': float(sum(stat['best_fitness'] for stat in evolution_stats))
            }
        }
    
    def bulk_recommendations(
        self,
        user_ids: List[int],
        top_k: int = 5
    ) -> Dict:
 
        results = {}
        for user_id in user_ids:
            results[user_id] = self.get_recommendations(user_id, top_k)
        return results
    
    def _get_default_recommendations(
        self,
        user_id: int,
        top_k: int
    ) -> Dict:

      
        all_products = self.data_handler.get_all_product_ids()
        behavior_summary = self.data_handler.behavior_scores.groupby('product_id')['score'].sum().sort_values(ascending=False)
        
        default_products = behavior_summary.head(top_k).index.tolist()
        
        recommendations = []
        for rank, product_id in enumerate(default_products, 1):
            product_info = self.data_handler.get_product_info(product_id)
            recommendations.append({
                'rank': int(rank),
                'product_id': int(product_id),
                'category': str(product_info.get('category', 'N/A')),
                'price': int(product_info.get('price', 0)),
                'behavior_score': 0,
                'user_rating': 0,
                'recommendation_reason': 'Popular product (user has no history)'
            })
        
        return {
            'success': True,
            'user_id': int(user_id),
            'total_interactions': 0,
            'recommendations': recommendations,
            'note': 'Default recommendations - user has no interaction history'
        }
    
    def _get_reason(self, score: float, rating: float) -> str:

        reasons = []
        
        if rating >= 4:
            reasons.append("highly rated by you")
        elif rating >= 3:
            reasons.append("positively rated")
        
        if score >= 5:
            reasons.append("frequently purchased")
        elif score >= 3:
            reasons.append("commonly viewed/clicked")
        
        if not reasons:
            reasons.append("related to your interests")
        
        return "; ".join(reasons)
    
    def compare_products(
        self,
        product_ids: List[int]
    ) -> List[Dict]:
 
        results = []
        for product_id in product_ids:
            product_info = self.data_handler.get_product_info(product_id)
            if product_info:
                # Get interaction statistics
                product_interactions = self.data_handler.behavior_scores[
                    self.data_handler.behavior_scores['product_id'] == product_id
                ]
                
                results.append({
                    'product_id': int(product_id),
                    'category': str(product_info.get('category')),
                    'price': int(product_info.get('price')),
                    'total_interactions': int(len(product_interactions)),
                    'avg_interaction_score': float(product_interactions['score'].mean()) if not product_interactions.empty else 0.0
                })
        
        return results
