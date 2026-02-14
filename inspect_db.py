
import sqlite3
import pandas as pd
import sys

# Set encoding to utf-8 for console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass # Python 3.6 or older might not support this

def show_db_content():
    try:
        conn = sqlite3.connect('house_predictions.db')
        
        print("\n" + "="*50)
        print("          🏠 DATABASE INSPECTION REPORT          ")
        print("="*50 + "\n")

        # Get list of tables
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📊 Tables Found: {[t[0] for t in tables]}")
        print("-" * 50)
        
        # Show predictions
        print("\n📋 LATEST 5 PREDICTIONS:")
        query_pred = "SELECT id, predicted_price, property_name, timestamp FROM predictions ORDER BY id DESC LIMIT 5"
        try:
            df = pd.read_sql_query(query_pred, conn)
            # Format currency
            if not df.empty:
                df['predicted_price'] = df['predicted_price'].apply(lambda x: f"${x:,.2f}")
                print(df.to_string(index=False))
            else:
                print("No predictions found.")
        except Exception as e:
            print(f"could not query predictions: {e}")

        print("\n" + "-" * 50)
        
        # Show alerts
        print("\n🔔 ACTIVE ALERTS:")
        query_alert = "SELECT * FROM alerts WHERE active=1"
        try:
            df_alerts = pd.read_sql_query(query_alert, conn)
            if not df_alerts.empty:
                df_alerts['target_price'] = df_alerts['target_price'].apply(lambda x: f"${x:,.2f}")
                print(df_alerts.to_string(index=False))
            else:
                print("No active alerts set.")
        except Exception as e:
            print(f"could not query alerts: {e}")
            
        print("\n" + "="*50 + "\n")
        conn.close()
        
    except Exception as e:
        print(f"❌ Error accessing database: {e}")

if __name__ == "__main__":
    show_db_content()
