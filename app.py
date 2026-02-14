"""
House Price Prediction API
Flask backend with ML model for price predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Load model and scaler
MODEL_PATH = 'house_price_model.pkl'
SCALER_PATH = 'scaler.pkl'
DATA_PATH = 'sample_data.csv'

model = None
scaler = None
sample_data = None

def load_model_files():
    """Load the trained model and scaler"""
    global model, scaler, sample_data
    
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("[SUCCESS] Model and scaler loaded successfully")
    else:
        print("[WARNING] Model files not found. Please run train_model.py first.")
    
    if os.path.exists(DATA_PATH):
        sample_data = pd.read_csv(DATA_PATH)
        print("[SUCCESS] Sample data loaded successfully")

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'message': 'House Price Prediction API',
        'model_loaded': model is not None
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict house price based on input features"""
    try:
        # Check if model is loaded
        if model is None or scaler is None:
            return jsonify({
                'error': 'Model not loaded. Please run train_model.py first.'
            }), 500
        
        # Get input data
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['area', 'bedrooms', 'bathrooms', 'age', 
                          'location_score', 'has_garage', 'has_garden']
        
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate data types and ranges
        try:
            area = float(data['area'])
            bedrooms = int(data['bedrooms'])
            bathrooms = int(data['bathrooms'])
            age = int(data['age'])
            location_score = int(data['location_score'])
            has_garage = int(data['has_garage'])
            has_garden = int(data['has_garden'])
            
            # Validate ranges
            if area < 100 or area > 10000:
                return jsonify({'error': 'Area must be between 100 and 10000 sq ft'}), 400
            if bedrooms < 1 or bedrooms > 10:
                return jsonify({'error': 'Bedrooms must be between 1 and 10'}), 400
            if bathrooms < 1 or bathrooms > 10:
                return jsonify({'error': 'Bathrooms must be between 1 and 10'}), 400
            if age < 0 or age > 100:
                return jsonify({'error': 'Age must be between 0 and 100 years'}), 400
            if location_score < 1 or location_score > 10:
                return jsonify({'error': 'Location score must be between 1 and 10'}), 400
            if has_garage not in [0, 1]:
                return jsonify({'error': 'Garage must be 0 or 1'}), 400
            if has_garden not in [0, 1]:
                return jsonify({'error': 'Garden must be 0 or 1'}), 400
                
        except (ValueError, TypeError) as e:
            return jsonify({'error': f'Invalid data type: {str(e)}'}), 400
        
        # Prepare features for prediction
        features = np.array([[
            area, bedrooms, bathrooms, age, 
            location_score, has_garage, has_garden
        ]])
        
        # Scale features
        features_scaled = scaler.transform(features)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        
        # Calculate confidence interval (using standard deviation of predictions)
        # Get predictions from all trees for uncertainty estimation
        tree_predictions = np.array([tree.predict(features_scaled)[0] 
                                     for tree in model.estimators_])
        std_dev = np.std(tree_predictions)
        
        return jsonify({
            'predicted_price': round(prediction, 2),
            'formatted_price': f"${prediction:,.2f}",
            'confidence_interval': {
                'lower': round(prediction - 1.96 * std_dev, 2),
                'upper': round(prediction + 1.96 * std_dev, 2)
            },
            'input_features': {
                'area': area,
                'bedrooms': bedrooms,
                'bathrooms': bathrooms,
                'age': age,
                'location_score': location_score,
                'has_garage': bool(has_garage),
                'has_garden': bool(has_garden)
            }
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Prediction failed: {str(e)}'
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dataset statistics"""
    try:
        if sample_data is None:
            return jsonify({
                'error': 'Sample data not available'
            }), 500
        
        stats = {
            'total_samples': len(sample_data),
            'price_stats': {
                'min': float(sample_data['price'].min()),
                'max': float(sample_data['price'].max()),
                'mean': float(sample_data['price'].mean()),
                'median': float(sample_data['price'].median())
            },
            'area_stats': {
                'min': int(sample_data['area'].min()),
                'max': int(sample_data['area'].max()),
                'mean': float(sample_data['area'].mean())
            },
            'feature_averages': {
                'bedrooms': float(sample_data['bedrooms'].mean()),
                'bathrooms': float(sample_data['bathrooms'].mean()),
                'age': float(sample_data['age'].mean()),
                'location_score': float(sample_data['location_score'].mean())
            }
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get statistics: {str(e)}'
        }), 500

if __name__ == '__main__':
    load_model_files()
    print("\n" + "="*50)
    print("House Price Prediction API Server")
    print("="*50)
    print("Server running on: http://localhost:5000")
    print("API Endpoints:")
    print("  - GET  /           : Health check")
    print("  - POST /api/predict : Predict house price")
    print("  - GET  /api/stats  : Get dataset statistics")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)
