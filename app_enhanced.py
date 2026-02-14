"""
Enhanced House Price Prediction API
Flask backend with ML model, database, and advanced features
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
import os
import json
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from database import db

app = Flask(__name__)
CORS(app)

# Load model and scaler
MODEL_PATH = 'house_price_model_enhanced.pkl'
SCALER_PATH = 'scaler_enhanced.pkl'
METADATA_PATH = 'model_metadata.json'

model = None
scaler = None
metadata = None

def load_model_files():
    """Load the trained model, scaler, and metadata"""
    global model, scaler, metadata
    
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("[SUCCESS] Enhanced model and scaler loaded")
    else:
        print("[WARNING] Enhanced model not found. Run train_model_enhanced.py first")
        # Fallback to original model
        if os.path.exists('house_price_model.pkl'):
            model = joblib.load('house_price_model.pkl')
            scaler = joblib.load('scaler.pkl')
            print("[INFO] Using original model as fallback")
    
    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH, 'r') as f:
            metadata = json.load(f)
        print("[SUCCESS] Model metadata loaded")

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'message': 'Enhanced House Price Prediction API',
        'version': '2.0',
        'model_loaded': model is not None,
        'features': metadata['features'] if metadata else [],
        'endpoints': [
            'GET /',
            'POST /api/predict',
            'GET /api/metadata',
            'GET /api/feature-importance',
            'POST /api/save-property',
            'GET /api/saved-properties',
            'GET /api/saved-properties/<id>',
            'PUT /api/saved-properties/<id>',
            'DELETE /api/saved-properties/<id>',
            'GET /api/history',
            'GET /api/history/<id>',
            'DELETE /api/history/<id>',
            'POST /api/compare',
            'GET /api/statistics',
            'GET /api/export/pdf/<prediction_id>',
            'GET /api/export/csv'
        ]
    })

@app.route('/api/metadata', methods=['GET'])
def get_metadata():
    """Get model metadata"""
    if metadata:
        return jsonify(metadata)
    return jsonify({'error': 'Metadata not available'}), 404

@app.route('/api/feature-importance', methods=['GET'])
def get_feature_importance():
    """Get feature importance from model"""
    try:
        if not os.path.exists('feature_importance.csv'):
            return jsonify({'error': 'Feature importance data not available'}), 404
        
        df = pd.read_csv('feature_importance.csv')
        importance_data = df.to_dict('records')
        
        return jsonify({
            'feature_importance': importance_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict house price with enhanced features (backward compatible)"""
    try:
        if model is None or scaler is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        data = request.get_json()
        
        # Check if this is an old format request (has 'age' instead of 'year_built')
        is_old_format = 'age' in data and 'year_built' not in data
        
        # Backward compatibility: Convert old format to new format
        if is_old_format:
            # Convert age to year_built
            current_year = datetime.now().year
            age = int(data.get('age', 0))
            data['year_built'] = current_year - age
            
            # Provide default values for missing enhanced features
            defaults = {
                'property_type': 0,  # House
                'city': 7,  # Tech Hub (default)
                'has_pool': 0,
                'has_basement': int(data.get('has_basement', 0)),
                'has_garage': int(data.get('has_garage', 0)),
                'has_garden': int(data.get('has_garden', 0)),
                'parking_spaces': 2,
                'renovated': 0,
                'dist_school': 2.0,
                'dist_transit': 1.0,
                'dist_shopping': 1.5,
                'lot_size': int(data.get('area', 2000) * 1.25),  # Estimate lot size
                'num_floors': 2,
                'floor_number': 0
            }
            
            # Add missing fields with defaults
            for key, value in defaults.items():
                if key not in data:
                    data[key] = value
        
        # Required fields for enhanced model
        required_fields = metadata['features'] if metadata else [
            'area', 'bedrooms', 'bathrooms', 'property_type', 'city',
            'year_built', 'has_pool', 'has_basement', 'has_garage',
            'has_garden', 'parking_spaces', 'renovated', 'dist_school',
            'dist_transit', 'dist_shopping', 'lot_size', 'num_floors', 'floor_number'
        ]
        
        # Validate required fields
        missing_fields = [f for f in required_fields if f not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Extract and validate features
        try:
            features_dict = {field: float(data[field]) for field in required_fields}
        except (ValueError, TypeError) as e:
            return jsonify({'error': f'Invalid data type: {str(e)}'}), 400
        
        # Prepare features array in correct order
        features = np.array([[features_dict[f] for f in required_fields]])
        
        # Scale features
        features_scaled = scaler.transform(features)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        
        # Calculate confidence interval
        tree_predictions = np.array([tree.predict(features_scaled)[0] 
                                     for tree in model.estimators_])
        std_dev = np.std(tree_predictions)
        confidence_lower = prediction - 1.96 * std_dev
        confidence_upper = prediction + 1.96 * std_dev
        
        # Save to database
        property_name = data.get('property_name', None)
        prediction_id = db.save_prediction(
            predicted_price=float(prediction),
            features=features_dict,
            confidence_lower=float(confidence_lower),
            confidence_upper=float(confidence_upper),
            property_name=property_name
        )
        
        response = {
            'prediction_id': prediction_id,
            'predicted_price': round(prediction, 2),
            'formatted_price': f"${prediction:,.2f}",
            'confidence_interval': {
                'lower': round(confidence_lower, 2),
                'upper': round(confidence_upper, 2),
                'formatted_lower': f"${confidence_lower:,.2f}",
                'formatted_upper': f"${confidence_upper:,.2f}"
            },
            'input_features': features_dict,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

@app.route('/api/save-property', methods=['POST'])
def save_property():
    """Save a property configuration"""
    try:
        data = request.get_json()
        
        if 'name' not in data or 'features' not in data:
            return jsonify({'error': 'Missing name or features'}), 400
        
        property_id = db.save_property(data['name'], data['features'])
        
        return jsonify({
            'success': True,
            'property_id': property_id,
            'message': 'Property saved successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/saved-properties', methods=['GET'])
def get_saved_properties():
    """Get all saved properties"""
    try:
        properties = db.get_saved_properties()
        return jsonify({'properties': properties})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/saved-properties/<int:property_id>', methods=['GET'])
def get_saved_property(property_id):
    """Get a specific saved property"""
    try:
        property_data = db.get_saved_property(property_id)
        if property_data:
            return jsonify(property_data)
        return jsonify({'error': 'Property not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/saved-properties/<int:property_id>', methods=['PUT'])
def update_saved_property(property_id):
    """Update a saved property"""
    try:
        data = request.get_json()
        success = db.update_saved_property(
            property_id,
            name=data.get('name'),
            features=data.get('features')
        )
        
        if success:
            return jsonify({'success': True, 'message': 'Property updated'})
        return jsonify({'error': 'Property not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/saved-properties/<int:property_id>', methods=['DELETE'])
def delete_saved_property(property_id):
    """Delete a saved property"""
    try:
        success = db.delete_saved_property(property_id)
        if success:
            return jsonify({'success': True, 'message': 'Property deleted'})
        return jsonify({'error': 'Property not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get prediction history"""
    try:
        limit = request.args.get('limit', 50, type=int)
        history = db.get_prediction_history(limit)
        return jsonify({'history': history, 'count': len(history)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:prediction_id>', methods=['GET'])
def get_history_item(prediction_id):
    """Get a specific prediction from history"""
    try:
        prediction = db.get_prediction_by_id(prediction_id)
        if prediction:
            return jsonify(prediction)
        return jsonify({'error': 'Prediction not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:prediction_id>', methods=['DELETE'])
def delete_history_item(prediction_id):
    """Delete a prediction from history"""
    try:
        success = db.delete_prediction(prediction_id)
        if success:
            return jsonify({'success': True, 'message': 'Prediction deleted'})
        return jsonify({'error': 'Prediction not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compare', methods=['POST'])
def compare_properties():
    """Compare multiple properties"""
    try:
        data = request.get_json()
        property_ids = data.get('property_ids', [])
        
        if not property_ids or len(property_ids) < 2:
            return jsonify({'error': 'At least 2 properties required for comparison'}), 400
        
        properties = []
        for prop_id in property_ids:
            prop = db.get_saved_property(prop_id)
            if prop:
                # Get prediction for this property
                features = prop['features']
                features_array = np.array([[features[f] for f in metadata['features']]])
                features_scaled = scaler.transform(features_array)
                prediction = model.predict(features_scaled)[0]
                
                prop['predicted_price'] = round(prediction, 2)
                properties.append(prop)
        
        return jsonify({
            'comparison': properties,
            'count': len(properties)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall statistics"""
    try:
        stats = db.get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/pdf/<int:prediction_id>', methods=['GET'])
def export_pdf(prediction_id):
    """Export prediction to PDF"""
    try:
        prediction = db.get_prediction_by_id(prediction_id)
        if not prediction:
            return jsonify({'error': 'Prediction not found'}), 404
        
        # Create PDF in memory
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # Title
        c.setFont("Helvetica-Bold", 24)
        c.drawString(1*inch, height - 1*inch, "House Price Prediction Report")
        
        # Prediction details
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1*inch, height - 1.5*inch, "Predicted Price:")
        c.setFont("Helvetica", 16)
        c.drawString(3*inch, height - 1.5*inch, f"${prediction['predicted_price']:,.2f}")
        
        # Confidence interval
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1*inch, height - 2*inch, "Confidence Range:")
        c.setFont("Helvetica", 12)
        c.drawString(3*inch, height - 2*inch, 
                    f"${prediction['confidence_lower']:,.2f} - ${prediction['confidence_upper']:,.2f}")
        
        # Features
        y_position = height - 2.5*inch
        c.setFont("Helvetica-Bold", 14)
        c.drawString(1*inch, y_position, "Property Features:")
        y_position -= 0.3*inch
        
        c.setFont("Helvetica", 10)
        for key, value in prediction['features'].items():
            c.drawString(1*inch, y_position, f"{key}: {value}")
            y_position -= 0.2*inch
            if y_position < 1*inch:
                break
        
        # Timestamp
        c.setFont("Helvetica-Italic", 8)
        c.drawString(1*inch, 0.5*inch, f"Generated: {prediction['timestamp']}")
        
        c.save()
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'prediction_{prediction_id}.pdf',
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """Export prediction history to CSV"""
    try:
        history = db.get_prediction_history(1000)
        
        # Convert to DataFrame
        rows = []
        for item in history:
            row = {
                'id': item['id'],
                'timestamp': item['timestamp'],
                'predicted_price': item['predicted_price'],
                'confidence_lower': item['confidence_lower'],
                'confidence_upper': item['confidence_upper'],
                'property_name': item['property_name']
            }
            # Add features
            row.update(item['features'])
            rows.append(row)
        
        df = pd.DataFrame(rows)
        
        # Create CSV in memory
        buffer = BytesIO()
        df.to_csv(buffer, index=False)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name='predictions_history.csv',
            mimetype='text/csv'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-trends', methods=['POST'])
def analyze_trends():
    """Analyze price trends for a property"""
    try:
        data = request.get_json()
        property_id = data.get('property_id')
        
        if not property_id:
            return jsonify({'error': 'property_id required'}), 400
        
        # Get price history
        history = db.get_price_history(property_id)
        
        # Generate simulated future predictions (simple linear projection)
        if len(history) >= 2:
            prices = [h['price'] for h in history]
            avg_change = (prices[-1] - prices[0]) / len(prices)
            
            # Project 12 months into future
            future_predictions = []
            last_price = prices[-1]
            for i in range(1, 13):
                projected_price = last_price + (avg_change * i)
                future_predictions.append({
                    'month': i,
                    'predicted_price': round(projected_price, 2)
                })
        else:
            future_predictions = []
        
        return jsonify({
            'history': history,
            'future_predictions': future_predictions,
            'trend': 'increasing' if len(history) >= 2 and prices[-1] > prices[0] else 'stable'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/find-similar', methods=['POST'])
def find_similar():
    """Find similar properties using ML-based similarity"""
    try:
        data = request.get_json()
        features = data.get('features')
        limit = data.get('limit', 5)
        
        if not features:
            return jsonify({'error': 'features required'}), 400
        
        # Get all predictions from history
        all_predictions = db.get_prediction_history(1000)
        
        # Calculate similarity scores using Euclidean distance
        similarities = []
        target_features = np.array([features.get(f, 0) for f in metadata['features']])
        
        for pred in all_predictions:
            pred_features = np.array([pred['features'].get(f, 0) for f in metadata['features']])
            
            # Normalize and calculate distance
            distance = np.linalg.norm(target_features - pred_features)
            similarity_score = 1 / (1 + distance)  # Convert distance to similarity
            
            similarities.append({
                'prediction': pred,
                'similarity_score': round(similarity_score, 4),
                'price_difference': round(pred['predicted_price'] - features.get('predicted_price', 0), 2)
            })
        
        # Sort by similarity and return top N
        similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return jsonify({
            'similar_properties': similarities[:limit],
            'count': len(similarities[:limit])
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/calculate-roi', methods=['POST'])
def calculate_roi():
    """Calculate investment ROI and metrics"""
    try:
        data = request.get_json()
        
        purchase_price = float(data.get('purchase_price', 0))
        down_payment_pct = float(data.get('down_payment_pct', 20))
        interest_rate = float(data.get('interest_rate', 6.5))
        loan_term_years = int(data.get('loan_term_years', 30))
        monthly_rent = float(data.get('monthly_rent', 0))
        annual_appreciation = float(data.get('annual_appreciation', 3.0))
        
        # Calculate loan details
        down_payment = purchase_price * (down_payment_pct / 100)
        loan_amount = purchase_price - down_payment
        monthly_rate = (interest_rate / 100) / 12
        num_payments = loan_term_years * 12
        
        # Monthly mortgage payment
        if monthly_rate > 0:
            monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)
        else:
            monthly_payment = loan_amount / num_payments
        
        # Calculate metrics
        monthly_cashflow = monthly_rent - monthly_payment
        annual_cashflow = monthly_cashflow * 12
        cash_on_cash_return = (annual_cashflow / down_payment) * 100 if down_payment > 0 else 0
        
        # Cap rate (assuming rent = NOI for simplicity)
        annual_rent = monthly_rent * 12
        cap_rate = (annual_rent / purchase_price) * 100 if purchase_price > 0 else 0
        
        # Future value projections
        projections = []
        for year in [5, 10, 20]:
            future_value = purchase_price * ((1 + annual_appreciation/100) ** year)
            equity = future_value - (loan_amount * max(0, (loan_term_years - year) / loan_term_years))
            total_return = equity - down_payment
            roi = (total_return / down_payment) * 100 if down_payment > 0 else 0
            
            projections.append({
                'years': year,
                'property_value': round(future_value, 2),
                'equity': round(equity, 2),
                'total_return': round(total_return, 2),
                'roi_percentage': round(roi, 2)
            })
        
        return jsonify({
            'loan_details': {
                'down_payment': round(down_payment, 2),
                'loan_amount': round(loan_amount, 2),
                'monthly_payment': round(monthly_payment, 2),
                'total_interest': round((monthly_payment * num_payments) - loan_amount, 2)
            },
            'cash_flow': {
                'monthly': round(monthly_cashflow, 2),
                'annual': round(annual_cashflow, 2)
            },
            'metrics': {
                'cash_on_cash_return': round(cash_on_cash_return, 2),
                'cap_rate': round(cap_rate, 2)
            },
            'projections': projections
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/market-comparison', methods=['POST'])
def market_comparison():
    """Compare property to market averages"""
    try:
        data = request.get_json()
        property_price = float(data.get('price', 0))
        property_area = float(data.get('area', 1))
        city = data.get('city', 0)
        
        # Get market statistics
        all_predictions = db.get_prediction_history(1000)
        
        if not all_predictions:
            return jsonify({'error': 'Insufficient market data'}), 400
        
        # Filter by city if provided
        city_predictions = [p for p in all_predictions if p['features'].get('city') == city]
        
        if not city_predictions:
            city_predictions = all_predictions  # Fallback to all data
        
        # Calculate market averages
        prices = [p['predicted_price'] for p in city_predictions]
        areas = [p['features'].get('area', 1) for p in city_predictions]
        price_per_sqft = [p / a for p, a in zip(prices, areas) if a > 0]
        
        market_avg_price = np.mean(prices)
        market_avg_sqft = np.mean(price_per_sqft) if price_per_sqft else 0
        property_price_per_sqft = property_price / property_area if property_area > 0 else 0
        
        # Calculate percentile
        percentile = (sum(1 for p in prices if p < property_price) / len(prices)) * 100
        
        # Value score (1-10)
        price_ratio = property_price / market_avg_price if market_avg_price > 0 else 1
        if price_ratio < 0.8:
            value_score = 9
        elif price_ratio < 0.9:
            value_score = 8
        elif price_ratio < 1.0:
            value_score = 7
        elif price_ratio < 1.1:
            value_score = 6
        elif price_ratio < 1.2:
            value_score = 5
        else:
            value_score = 4
        
        return jsonify({
            'property': {
                'price': property_price,
                'price_per_sqft': round(property_price_per_sqft, 2)
            },
            'market': {
                'average_price': round(market_avg_price, 2),
                'average_price_per_sqft': round(market_avg_sqft, 2),
                'sample_size': len(city_predictions)
            },
            'comparison': {
                'price_difference': round(property_price - market_avg_price, 2),
                'price_difference_pct': round(((property_price / market_avg_price) - 1) * 100, 2) if market_avg_price > 0 else 0,
                'percentile': round(percentile, 1),
                'value_score': value_score,
                'rating': 'Excellent Value' if value_score >= 8 else 'Good Value' if value_score >= 6 else 'Fair Value'
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['POST'])
def create_alert():
    """Create a price alert"""
    try:
        data = request.get_json()
        
        property_id = data.get('property_id')
        target_price = float(data.get('target_price'))
        condition = data.get('condition', 'below')  # 'above', 'below', 'equals'
        
        if not property_id or not target_price:
            return jsonify({'error': 'property_id and target_price required'}), 400
        
        alert_id = db.create_alert(property_id, target_price, condition)
        
        return jsonify({
            'success': True,
            'alert_id': alert_id,
            'message': f'Alert created: notify when price is {condition} ${target_price:,.2f}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get all alerts"""
    try:
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        alerts = db.get_alerts(active_only)
        
        return jsonify({
            'alerts': alerts,
            'count': len(alerts)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    """Delete an alert"""
    try:
        success = db.delete_alert(alert_id)
        
        if success:
            return jsonify({'success': True, 'message': 'Alert deleted'})
        return jsonify({'error': 'Alert not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    load_model_files()
    print("\n" + "="*60)
    print("ENHANCED HOUSE PRICE PREDICTION API SERVER")
    print("="*60)
    print("Server running on: http://localhost:5000")
    print("\nEndpoints:")
    print("  Health & Info:")
    print("    GET  /                      - API status")
    print("    GET  /api/metadata          - Model metadata")
    print("    GET  /api/feature-importance - Feature importance")
    print("  Predictions:")
    print("    POST /api/predict           - Make prediction")
    print("    GET  /api/history           - Get history")
    print("    GET  /api/history/<id>      - Get specific prediction")
    print("    DELETE /api/history/<id>    - Delete prediction")
    print("  Saved Properties:")
    print("    POST /api/save-property     - Save property")
    print("    GET  /api/saved-properties  - Get all saved")
    print("    GET  /api/saved-properties/<id> - Get specific")
    print("    PUT  /api/saved-properties/<id> - Update property")
    print("    DELETE /api/saved-properties/<id> - Delete property")
    print("  Analysis:")
    print("    POST /api/compare           - Compare properties")
    print("    GET  /api/statistics        - Get statistics")
    print("  Advanced Features (NEW):")
    print("    POST /api/analyze-trends    - Price trends & predictions")
    print("    POST /api/find-similar      - Find similar properties")
    print("    POST /api/calculate-roi     - Investment ROI analysis")
    print("    POST /api/market-comparison - Market value comparison")
    print("  Alerts (NEW):")
    print("    POST /api/alerts            - Create price alert")
    print("    GET  /api/alerts            - Get all alerts")
    print("    DELETE /api/alerts/<id>     - Delete alert")
    print("  Export:")
    print("    GET  /api/export/pdf/<id>   - Export to PDF")
    print("    GET  /api/export/csv        - Export to CSV")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
