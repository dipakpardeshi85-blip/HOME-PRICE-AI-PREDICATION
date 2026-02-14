"""
House Price Prediction Model Training Script
Generates synthetic dataset and trains a Random Forest model
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

def generate_dataset(n_samples=1000):
    """Generate synthetic house price dataset"""
    np.random.seed(42)
    
    # Generate features
    area = np.random.randint(500, 5000, n_samples)  # Square feet
    bedrooms = np.random.randint(1, 6, n_samples)
    bathrooms = np.random.randint(1, 5, n_samples)
    age = np.random.randint(0, 50, n_samples)  # Years
    location_score = np.random.randint(1, 11, n_samples)  # 1-10 rating
    has_garage = np.random.randint(0, 2, n_samples)  # 0 or 1
    has_garden = np.random.randint(0, 2, n_samples)  # 0 or 1
    
    # Generate price based on features with realistic relationships
    base_price = 50000
    price = (
        base_price +
        area * 150 +  # $150 per sq ft
        bedrooms * 25000 +  # $25k per bedroom
        bathrooms * 15000 +  # $15k per bathroom
        location_score * 30000 +  # $30k per location point
        has_garage * 20000 +  # $20k for garage
        has_garden * 15000 +  # $15k for garden
        -age * 2000 +  # Depreciation $2k per year
        np.random.normal(0, 50000, n_samples)  # Random noise
    )
    
    # Ensure no negative prices
    price = np.maximum(price, 50000)
    
    # Create DataFrame
    df = pd.DataFrame({
        'area': area,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'age': age,
        'location_score': location_score,
        'has_garage': has_garage,
        'has_garden': has_garden,
        'price': price
    })
    
    return df

def train_model():
    """Train and save the house price prediction model"""
    print("Generating dataset...")
    df = generate_dataset(1000)
    
    # Prepare features and target
    X = df.drop('price', axis=1)
    y = df['price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale features
    print("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    print("Training Random Forest model...")
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    print("\nEvaluating model...")
    train_pred = model.predict(X_train_scaled)
    test_pred = model.predict(X_test_scaled)
    
    train_mae = mean_absolute_error(y_train, train_pred)
    test_mae = mean_absolute_error(y_test, test_pred)
    train_r2 = r2_score(y_train, train_pred)
    test_r2 = r2_score(y_test, test_pred)
    
    print(f"Training MAE: ${train_mae:,.2f}")
    print(f"Testing MAE: ${test_mae:,.2f}")
    print(f"Training R²: {train_r2:.4f}")
    print(f"Testing R²: {test_r2:.4f}")
    
    # Save model and scaler
    print("\nSaving model and scaler...")
    joblib.dump(model, 'house_price_model.pkl')
    joblib.dump(scaler, 'scaler.pkl')
    
    # Save sample data for statistics
    df.to_csv('sample_data.csv', index=False)
    
    print("\n[SUCCESS] Model training complete!")
    print("[SUCCESS] Saved: house_price_model.pkl")
    print("[SUCCESS] Saved: scaler.pkl")
    print("[SUCCESS] Saved: sample_data.csv")
    
    # Feature importance
    print("\nFeature Importance:")
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    print(feature_importance.to_string(index=False))

if __name__ == "__main__":
    train_model()
