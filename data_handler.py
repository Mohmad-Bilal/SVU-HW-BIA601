
import pandas as pd
from typing import Dict, List, Tuple
import os


class DataHandler:
   
    
    def __init__(self, data_dir: str = '.'):

        self.data_dir = data_dir
        self.behavior_data = None
        self.users_data = None
        self.products_data = None
        self.ratings_data = None
        self.behavior_scores = None  
        
    def load_all_data(self) -> bool:
      
        try:
            self.behavior_data = pd.read_excel(
                os.path.join(self.data_dir, 'behavior_15500.xlsx')
            )
            self.users_data = pd.read_excel(
                os.path.join(self.data_dir, 'users.xlsx')
            )
            self.products_data = pd.read_excel(
                os.path.join(self.data_dir, 'products.xlsx')
            )
            self.ratings_data = pd.read_excel(
                os.path.join(self.data_dir, 'ratings.xlsx')
            )
            self._prepare_behavior_scores()
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def _prepare_behavior_scores(self):
   
        
        behavior_copy = self.behavior_data.copy()
        behavior_copy['score'] = (
            behavior_copy['viewed'] * 1 + 
            behavior_copy['clicked'] * 2 + 
            behavior_copy['purchased'] * 5
        )
        self.behavior_scores = behavior_copy[['user_id', 'product_id', 'score']]
    
    def get_user_products_scores(self, user_id: int) -> Dict[int, float]:

        if self.behavior_scores is None:
            return {}
        
        user_scores = self.behavior_scores[
            self.behavior_scores['user_id'] == user_id
        ]
        return dict(zip(user_scores['product_id'], user_scores['score']))
    
    def get_product_info(self, product_id: int) -> Dict:
        if self.products_data is None:
            return {}
        
        product = self.products_data[
            self.products_data['product_id'] == product_id
        ]
        if product.empty:
            return {}
        
        row = product.iloc[0]
        return {
            'product_id': product_id,
            'category': row['category'],
            'price': row['price']
        }
    
    def get_all_product_ids(self) -> List[int]:
        if self.products_data is None:
            return []
        return self.products_data['product_id'].tolist()
    
    def get_user_rating(self, user_id: int, product_id: int) -> float:
 
        if self.ratings_data is None:
            return 0
        
        rating = self.ratings_data[
            (self.ratings_data['user_id'] == user_id) &
            (self.ratings_data['product_id'] == product_id)
        ]
        
        if rating.empty:
            return 0
        return rating.iloc[0]['rating']
    
    def get_user_behavior_summary(self, user_id: int) -> Dict:
        if self.behavior_scores is None:
            return {}
        
        user_behavior = self.behavior_scores[
            self.behavior_scores['user_id'] == user_id
        ]
        
        return {
            'total_interactions': len(user_behavior),
            'total_score': user_behavior['score'].sum(),
            'avg_score': user_behavior['score'].mean(),
            'unique_products': user_behavior['product_id'].nunique()
        }
    
    def validate_user_exists(self, user_id: int) -> bool:
        if self.users_data is None:
            return False
        return user_id in self.users_data['user_id'].values
    
    def validate_product_exists(self, product_id: int) -> bool:
        
        if self.products_data is None:
            return False
        return product_id in self.products_data['product_id'].values
