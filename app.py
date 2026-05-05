
from flask import Flask, request, jsonify
from data_handler import DataHandler
from flask import render_template
# from flask_cors import CORS
from recommender_service import RecommenderService
import os
# from flask_cors import CORS
# CORS(app)


app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
# CORS(app)


data_handler = DataHandler(data_dir='./data')
recommender_service = None


@app.before_request
def initialize():
    
    global recommender_service
    if recommender_service is None:
        if not data_handler.load_all_data():
            return jsonify({'error': 'Failed to load data'}), 500
        recommender_service = RecommenderService(data_handler)



@app.route('/')
def index():
  
    return render_template('index.html')

@app.route('/store')
def store():

    if data_handler.products_data is not None:
        products = data_handler.products_data.head(50).to_dict('records')
    else:
        products = []
    return render_template('store.html', products=products)

@app.route('/cart')
def cart():
   
    return render_template('cart.html')

@app.route('/api/products')
def get_all_products():
    if data_handler.products_data is not None:
    
        products = data_handler.products_data.head(200).to_dict('records')
        return jsonify(products)
    return jsonify([])

# ============== RECOMMENDATION ENDPOINTS ==============

@app.route('/api/recommendations/<int:user_id>', methods=['GET'])
def get_recommendations(user_id):

    try:
        top_k = request.args.get('top_k', 5, type=int)
        top_k = min(max(top_k, 1), 20)  # Clamp between 1-20
        
        result = recommender_service.get_recommendations(user_id, top_k)
        
        include_stats = request.args.get('include_stats', 'false').lower() == 'true'
        if not include_stats and 'evolution_stats' in result:
            del result['evolution_stats']
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/recommendations/bulk', methods=['POST'])
def get_bulk_recommendations():

    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        top_k = data.get('top_k', 5)
        top_k = min(max(top_k, 1), 20)
        
        if not user_ids:
            return jsonify({'error': 'user_ids list is required'}), 400
        
        results = recommender_service.bulk_recommendations(user_ids, top_k)
        
        return jsonify({
            'success': True,
            'total_users': len(user_ids),
            'results': results
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============== PRODUCT INFORMATION ENDPOINTS ==============

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product_info(product_id):

    try:
        product_info = data_handler.get_product_info(product_id)
        
        if not product_info:
            return jsonify({'error': 'Product not found'}), 404
        
        # Get interaction statistics
        product_interactions = data_handler.behavior_scores[
            data_handler.behavior_scores['product_id'] == product_id
        ]
        
        product_info['total_interactions'] = int(len(product_interactions))
        product_info['avg_interaction_score'] = float(
            product_interactions['score'].mean() 
            if not product_interactions.empty else 0
        )
        product_info['product_id'] = int(product_info['product_id'])
        product_info['price'] = int(product_info['price'])
        product_info['category'] = str(product_info['category'])
        
        return jsonify(product_info), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/products/compare', methods=['POST'])
def compare_products():

    try:
        data = request.get_json()
        product_ids = data.get('product_ids', [])
        
        if not product_ids:
            return jsonify({'error': 'product_ids list is required'}), 400
        
        comparison = recommender_service.compare_products(product_ids)
        
        return jsonify({
            'success': True,
            'count': len(comparison),
            'products': comparison
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============== USER INFORMATION ENDPOINTS ==============

@app.route('/api/users/<int:user_id>/behavior', methods=['GET'])
def get_user_behavior(user_id):

    try:
        if not data_handler.validate_user_exists(user_id):
            return jsonify({'error': 'User not found'}), 404
        
        summary = data_handler.get_user_behavior_summary(user_id)
        summary['user_id'] = int(user_id)
        summary['total_interactions'] = int(summary.get('total_interactions', 0))
        summary['total_score'] = int(summary.get('total_score', 0))
        summary['avg_score'] = float(summary.get('avg_score', 0))
        summary['unique_products'] = int(summary.get('unique_products', 0))
        
        return jsonify(summary), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============== SYSTEM ENDPOINTS ==============

@app.route('/api/system/stats', methods=['GET'])
def get_system_stats():

    try:
        categories_list = data_handler.products_data['category'].unique().tolist()
        categories_list = [str(c) for c in categories_list]
        
        return jsonify({
            'total_users': int(len(data_handler.users_data)),
            'total_products': int(len(data_handler.products_data)),
            'total_interactions': int(len(data_handler.behavior_scores)),
            'total_ratings': int(len(data_handler.ratings_data)),
            'categories': categories_list
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/system/health', methods=['GET'])
def health_check():
   
    return jsonify({
        'status': 'healthy',
        'data_loaded': data_handler.behavior_data is not None
    }), 200


# ============== ERROR HANDLERS ==============

@app.errorhandler(404)
def not_found(error):
    
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(405)
def method_not_allowed(error):
   
    return jsonify({'error': 'Method not allowed'}), 405


@app.errorhandler(500)
def internal_error(error):
   
    return jsonify({'error': 'Internal server error'}), 500


# ============== MAIN ==============

if __name__ == '__main__':
   
    required_files = [
        'data/behavior_15500.xlsx',
        'data/users.xlsx',
        'data/products.xlsx',
        'data/ratings.xlsx'
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        print(f"Error: Missing data files: {missing_files}")
        exit(1)
    
    
    import sys
    port = 5000
    if '--port' in sys.argv:
        port_idx = sys.argv.index('--port') + 1
        if port_idx < len(sys.argv):
            port = int(sys.argv[port_idx])
    

    print("\n" + "="*40)
    print(f"You are connected successfully on port: {port}")
    print("="*40 + "\n")
    try:
        app.run(debug=True, host='0.0.0.0', port=port)
    except OSError as e:
        print(f"\n❌ Error: Port {port} is already in use!")
        print(f"Try a different port: python app.py --port 5001")
        exit(1)




