"""
Enhanced House Price Prediction Model Training Script
Generates comprehensive dataset with 15+ features and trains Random Forest model
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import joblib
import json

# City/Neighborhood mapping
CITIES = [
    'Downtown', 'Suburbs', 'Waterfront', 'Historic District', 'Business District',
    'University Area', 'Arts District', 'Tech Hub', 'Green Valley', 'Hillside',
    'Lakeside', 'Riverside', 'Mountain View', 'Coastal', 'Urban Core',
    'Residential Park', 'Shopping District', 'Industrial Zone', 'Airport Area', 'Rural'
]

PROPERTY_TYPES = ['House', 'Apartment', 'Condo', 'Townhouse']

def generate_enhanced_dataset(n_samples=5000):
    """Generate comprehensive synthetic house price dataset with 15+ features"""
    np.random.seed(42)
    
    # Basic features
    area = np.random.randint(500, 5000, n_samples)
    bedrooms = np.random.randint(1, 6, n_samples)
    bathrooms = np.random.randint(1, 5, n_samples)
    
    # Property type (0=House, 1=Apartment, 2=Condo, 3=Townhouse)
    property_type = np.random.randint(0, 4, n_samples)
    
    # Location (0-19 for different cities/neighborhoods)
    city = np.random.randint(0, 20, n_samples)
    
    # Year built (1950-2024)
    year_built = np.random.randint(1950, 2025, n_samples)
    
    # Amenities
    has_pool = np.random.randint(0, 2, n_samples)
    has_basement = np.random.randint(0, 2, n_samples)
    has_garage = np.random.randint(0, 2, n_samples)
    has_garden = np.random.randint(0, 2, n_samples)
    parking_spaces = np.random.randint(0, 6, n_samples)
    renovated = np.random.randint(0, 2, n_samples)
    
    # Distance to amenities (in km)
    dist_school = np.random.uniform(0.1, 10, n_samples)
    dist_transit = np.random.uniform(0.1, 5, n_samples)
    dist_shopping = np.random.uniform(0.1, 10, n_samples)
    
    # Additional features
    lot_size = area + np.random.randint(100, 2000, n_samples)  # Lot size >= house size
    num_floors = np.where(property_type == 0, np.random.randint(1, 4, n_samples), 1)  # Houses can have multiple floors
    floor_number = np.where(property_type == 1, np.random.randint(1, 21, n_samples), 0)  # Apartments have floor numbers
    
    # Calculate age from year built
    current_year = 2024
    age = current_year - year_built
    
    # Generate price based on complex relationships
    base_price = 100000
    
    # Property type multipliers
    type_multipliers = [1.2, 0.8, 1.0, 1.1]  # House, Apartment, Condo, Townhouse
    type_mult = np.array([type_multipliers[pt] for pt in property_type])
    
    # City multipliers (some cities are more expensive)
    city_multipliers = np.random.uniform(0.7, 1.8, 20)
    city_mult = np.array([city_multipliers[c] for c in city])
    
    price = (
        base_price * type_mult * city_mult +
        area * 180 +  # $180 per sq ft
        bedrooms * 30000 +
        bathrooms * 20000 +
        lot_size * 20 +  # Lot size value
        has_pool * 50000 +
        has_basement * 35000 +
        has_garage * 25000 +
        has_garden * 18000 +
        parking_spaces * 8000 +
        renovated * 40000 +
        num_floors * 15000 +
        -age * 2500 +  # Depreciation
        -dist_school * 3000 +  # Closer to school = higher price
        -dist_transit * 5000 +  # Closer to transit = higher price
        -dist_shopping * 2000 +  # Closer to shopping = higher price
        np.where(floor_number > 10, 20000, 0) +  # High floor premium
        np.random.normal(0, 60000, n_samples)  # Random noise
    )
    
    # Ensure no negative prices
    price = np.maximum(price, 80000)
    
    # Create DataFrame
    df = pd.DataFrame({
        'area': area,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'property_type': property_type,
        'city': city,
        'year_built': year_built,
        'has_pool': has_pool,
        'has_basement': has_basement,
        'has_garage': has_garage,
        'has_garden': has_garden,
        'parking_spaces': parking_spaces,
        'renovated': renovated,
        'dist_school': dist_school,
        'dist_transit': dist_transit,
        'dist_shopping': dist_shopping,
        'lot_size': lot_size,
        'num_floors': num_floors,
        'floor_number': floor_number,
        'price': price
    })
    
    return df

def train_enhanced_model():
    """Train and save the enhanced house price prediction model"""
    print("="*60)
    print("ENHANCED HOUSE PRICE PREDICTION MODEL TRAINING")
    print("="*60)
    
    print("\n[1/6] Generating enhanced dataset with 5,000 samples...")
    df = generate_enhanced_dataset(5000)
    
    print(f"      Dataset shape: {df.shape}")
    print(f"      Features: {df.shape[1] - 1}")
    print(f"      Price range: ${df['price'].min():,.0f} - ${df['price'].max():,.0f}")
    
    # Prepare features and target
    X = df.drop('price', axis=1)
    y = df['price']
    
    print(f"\n[2/6] Feature list:")
    for i, col in enumerate(X.columns, 1):
        print(f"      {i:2d}. {col}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"\n[3/6] Scaling features...")
    print(f"      Training samples: {len(X_train)}")
    print(f"      Testing samples: {len(X_test)}")
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model with more trees
    print(f"\n[4/6] Training Random Forest model (200 trees)...")
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        verbose=0
    )
    model.fit(X_train_scaled, y_train)
    
    # Cross-validation
    print(f"\n[5/6] Performing cross-validation...")
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, 
                                 scoring='r2', n_jobs=-1)
    print(f"      CV R² scores: {cv_scores}")
    print(f"      Mean CV R²: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    
    # Evaluate model
    print(f"\n[6/6] Evaluating model performance...")
    train_pred = model.predict(X_train_scaled)
    test_pred = model.predict(X_test_scaled)
    
    train_mae = mean_absolute_error(y_train, train_pred)
    test_mae = mean_absolute_error(y_test, test_pred)
    train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
    train_r2 = r2_score(y_train, train_pred)
    test_r2 = r2_score(y_test, test_pred)
    
    print(f"\n      Training Metrics:")
    print(f"      - MAE:  ${train_mae:,.2f}")
    print(f"      - RMSE: ${train_rmse:,.2f}")
    print(f"      - R²:   {train_r2:.4f}")
    
    print(f"\n      Testing Metrics:")
    print(f"      - MAE:  ${test_mae:,.2f}")
    print(f"      - RMSE: ${test_rmse:,.2f}")
    print(f"      - R²:   {test_r2:.4f}")
    
    # Feature importance
    print(f"\n      Feature Importance (Top 10):")
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    for idx, row in feature_importance.head(10).iterrows():
        print(f"      {row['feature']:20s}: {row['importance']:.4f}")
    
    # Save model, scaler, and metadata
    print(f"\n[SAVING] Saving model files...")
    joblib.dump(model, 'house_price_model_enhanced.pkl')
    joblib.dump(scaler, 'scaler_enhanced.pkl')
    df.to_csv('sample_data_enhanced.csv', index=False)
    
    # Save feature importance
    feature_importance.to_csv('feature_importance.csv', index=False)
    
    # Save metadata
    metadata = {
        'features': list(X.columns),
        'n_samples': len(df),
        'n_features': len(X.columns),
        'test_r2': float(test_r2),
        'test_mae': float(test_mae),
        'test_rmse': float(test_rmse),
        'cities': CITIES,
        'property_types': PROPERTY_TYPES,
        'model_type': 'RandomForestRegressor',
        'n_estimators': 200
    }
    
    with open('model_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n[SUCCESS] Model training complete!")
    print(f"[SUCCESS] Saved: house_price_model_enhanced.pkl ({len(X.columns)} features)")
    print(f"[SUCCESS] Saved: scaler_enhanced.pkl")
    print(f"[SUCCESS] Saved: sample_data_enhanced.csv")
    print(f"[SUCCESS] Saved: feature_importance.csv")
    print(f"[SUCCESS] Saved: model_metadata.json")
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE - Model Ready for Deployment")
    print("="*60)

if __name__ == "__main__":
    train_enhanced_model()
