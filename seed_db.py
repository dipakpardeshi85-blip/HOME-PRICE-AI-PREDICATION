
import sqlite3
import json
from datetime import datetime, timedelta
import random

def seed_database():
    try:
        conn = sqlite3.connect('house_predictions.db')
        cursor = conn.cursor()
        
        # Define properties
        properties = [
            {
                'name': 'Sample Family Home',
                'base_price': 750000,
                'trend': 0.005, # Moderate growth
                'features': {
                    'area': 2500, 'bedrooms': 4, 'bathrooms': 3, 'property_type': 0, 
                    'city': 7, 'year_built': 2015, 'has_pool': 1, 'has_basement': 1, 
                    'has_garage': 1, 'has_garden': 1, 'parking_spaces': 2, 'renovated': 1,
                    'dist_school': 1.5, 'dist_transit': 2.0, 'dist_shopping': 1.0, 
                    'lot_size': 5000, 'num_floors': 2, 'floor_number': 0
                }
            },
            {
                'name': 'Luxury Villa',
                'base_price': 1200000,
                'trend': 0.008, # High growth
                'features': {
                    'area': 4500, 'bedrooms': 5, 'bathrooms': 4, 'property_type': 0, 
                    'city': 1, 'year_built': 2020, 'has_pool': 1, 'has_basement': 1, 
                    'has_garage': 1, 'has_garden': 1, 'parking_spaces': 3, 'renovated': 1,
                    'dist_school': 5.0, 'dist_transit': 5.0, 'dist_shopping': 2.0,
                    'lot_size': 10000, 'num_floors': 3, 'floor_number': 0
                }
            },
            {
                'name': 'Downtown Condo',
                'base_price': 450000,
                'trend': 0.003, # Stable
                'features': {
                    'area': 950, 'bedrooms': 2, 'bathrooms': 2, 'property_type': 1, 
                    'city': 7, 'year_built': 2018, 'has_pool': 1, 'has_basement': 0, 
                    'has_garage': 1, 'has_garden': 0, 'parking_spaces': 1, 'renovated': 0,
                    'dist_school': 0.5, 'dist_transit': 0.1, 'dist_shopping': 0.2,
                    'lot_size': 0, 'num_floors': 1, 'floor_number': 15
                }
            },
            {
                'name': 'Investment Apartment',
                'base_price': 250000,
                'trend': -0.002, # Slight decline
                'features': {
                    'area': 600, 'bedrooms': 1, 'bathrooms': 1, 'property_type': 1, 
                    'city': 3, 'year_built': 2005, 'has_pool': 0, 'has_basement': 0, 
                    'has_garage': 0, 'has_garden': 0, 'parking_spaces': 0, 'renovated': 0,
                    'dist_school': 1.0, 'dist_transit': 0.5, 'dist_shopping': 1.0,
                    'lot_size': 0, 'num_floors': 1, 'floor_number': 3
                }
            }
        ]
        
        print("Seeding database...")
        
        count = 0
        for prop in properties:
            # Check if property already exists
            cursor.execute("SELECT id FROM saved_properties WHERE name = ?", (prop['name'],))
            existing = cursor.fetchone()
            
            if existing:
                print(f"Skipping {prop['name']} (already exists)")
                continue

            cursor.execute('''
                INSERT INTO saved_properties (name, features, created_at, updated_at)
                VALUES (?, ?, ?, ?)
            ''', (prop['name'], json.dumps(prop['features']), datetime.now(), datetime.now()))
            
            property_id = cursor.lastrowid
            count += 1
            print(f"Created property: {prop['name']} (ID: {property_id})")
            
            # Add 24 months of price history
            current_price = prop['base_price']
            # Start from 24 months ago
            start_price = current_price / ((1 + prop['trend']) ** 24)
            
            for i in range(24):
                date = datetime.now() - timedelta(days=(24-i)*30)
                # Apply trend + randomness
                price = start_price * ((1 + prop['trend']) ** i) + random.uniform(-2000, 2000)
                
                cursor.execute('''
                    INSERT INTO price_history (property_id, price, timestamp)
                    VALUES (?, ?, ?)
                ''', (property_id, price, date))
                
        conn.commit()
        conn.close()
        
        if count > 0:
            print(f"\nSuccessfully added {count} new properties with history data!")
        else:
            print("\nDatabase is already seeded.")
            
    except Exception as e:
        print(f"Error seeding database: {e}")

if __name__ == "__main__":
    seed_database()
