
# 🏠 House Price Predictor Pro - Enhanced Edition

> **Advanced AI-Powered Real Estate Valuation Platform**  
> Machine Learning • 18 Features • 92% Accuracy • Full-Stack Application

![Status](https://img.shields.io/badge/Status-Production%20Ready-success)
![ML Model](https://img.shields.io/badge/ML%20Model-Random%20Forest-blue)
![Accuracy](https://img.shields.io/badge/R²%20Score-92.06%25-brightgreen)
![Features](https://img.shields.io/badge/Features-18-orange)

---

## ✨ Features

### 🤖 Enhanced Machine Learning
- **18 comprehensive features** (property type, city, amenities, distances)
- **92% R² accuracy** with Random Forest (200 trees)
- **5,000 training samples** for robust predictions
- **Cross-validated** performance (90.95% ± 0.71%)

### 🎨 Modern User Interface
- **5 interactive tabs**: Predict, Compare, History, Mortgage, Saved
- **Light/Dark theme** switcher with persistent preferences
- **Responsive design** for all devices
- **Glassmorphism effects** and smooth animations

### 💾 Data Persistence
- **SQLite database** for predictions and saved properties
- **Automatic history** tracking
- **Property comparison** sessions
- **Export to PDF/CSV**

### 📊 Advanced Analytics
- **Feature importance** visualization with Chart.js
- **Confidence intervals** for predictions
- **Property comparison** side-by-side
- **Mortgage calculator** with amortization

### 🚀 RESTful API
- **15+ endpoints** for comprehensive functionality
- **JSON responses** with detailed metadata
- **CORS enabled** for cross-origin requests
- **Error handling** and validation

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Modern web browser (Chrome, Firefox, Edge)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   # Clone repository
   git clone <repository-url>
   cd "HOUSE PRICE PREDICATION SYSTEM"
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Train the enhanced model** (if not already trained):
   ```bash
   python train_model_enhanced.py
   ```

4. **Seed the database** (Optional - Populates Trends/History):
   ```bash
   python seed_db.py
   ```

5. **Start the enhanced Flask server:**
   ```bash
   python app_enhanced.py
   ```

6. **Open the enhanced frontend:**
   - Open `index_enhanced.html` in your browser
   - Or navigate to `http://localhost:5000` (if serving static files)

---

## 📖 Usage Guide

### Making Predictions

1. **Select Property Type**
   - Choose from House, Apartment, Condo, or Townhouse

2. **Enter Basic Features**
   - Area, lot size, bedrooms, bathrooms
   - Year built, floors, parking spaces

3. **Choose Location**
   - Select from 20 cities/neighborhoods

4. **Set Distances to Amenities**
   - Use sliders for school, transit, shopping

5. **Select Amenities**
   - Pool, basement, garage, garden, renovated

6. **Click "Predict Price"**
   - View estimated price with confidence interval
   - See feature importance chart

### Saving Properties

- Click **"Save Configuration"** to store property details
- Access saved properties in the **Saved** tab
- Load configurations for quick predictions

### Using Mortgage Calculator

1. Navigate to **Mortgage** tab
2. Enter loan amount and down payment
3. Set interest rate and loan term
4. Click **"Calculate"** for monthly payment and total costs

### Viewing History

- Navigate to **History** tab
- View all past predictions with timestamps
- Export to CSV for analysis
- Delete individual predictions

### Comparing Properties

- Save multiple properties
- Navigate to **Compare** tab
- Select properties to compare side-by-side

---

## 🔌 API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### Predictions
```http
POST /api/predict
Content-Type: application/json

{
  "area": 2000,
  "bedrooms": 3,
  "bathrooms": 2,
  "property_type": 0,
  "city": 7,
  "year_built": 2015,
  "has_pool": 0,
  "has_basement": 1,
  "has_garage": 1,
  "has_garden": 1,
  "parking_spaces": 2,
  "renovated": 0,
  "dist_school": 2.0,
  "dist_transit": 1.0,
  "dist_shopping": 1.5,
  "lot_size": 2500,
  "num_floors": 2,
  "floor_number": 0,
  "property_name": "My House"
}
```

**Response:**
```json
{
  "prediction_id": 1,
  "predicted_price": 825000.50,
  "formatted_price": "$825,000.50",
  "confidence_interval": {
    "lower": 750000.00,
    "upper": 900000.00
  }
}
```

#### History
```http
GET /api/history?limit=50
```

#### Saved Properties
```http
POST /api/save-property
GET /api/saved-properties
GET /api/saved-properties/<id>
DELETE /api/saved-properties/<id>
```

#### Export
```http
GET /api/export/pdf/<prediction_id>
GET /api/export/csv
```

#### Statistics
```http
GET /api/statistics
GET /api/feature-importance
GET /api/metadata
```

---

## 📊 Model Performance

| Metric | Training | Testing |
|--------|----------|---------|
| MAE | $29,622.95 | $62,890.86 |
| RMSE | $37,957.26 | $79,687.11 |
| R² Score | 0.9817 | **0.9206** |

**Cross-Validation:** 0.9095 ± 0.0071

### Feature Importance (Top 5)

1. **Area** (86.26%) - Most significant factor
2. **Year Built** (4.54%) - Property age impact
3. **Bedrooms** (1.87%) - Room count
4. **Lot Size** (0.96%) - Land value
5. **City** (0.90%) - Location premium

---

## 🎨 Theme Support

### Dark Mode (Default)
- Modern dark background
- High contrast for readability
- Reduced eye strain

### Light Mode
- Clean white background
- Professional appearance
- Toggle with ☀️/🌙 button

Preference saved in browser localStorage.

---

## 📁 Project Structure

```
HOUSE PRICE PREDICATION SYSTEM/
├── Backend (Enhanced)
│   ├── app_enhanced.py          # Flask API (15+ endpoints)
│   ├── train_model_enhanced.py  # ML training script
│   ├── database.py              # SQLite manager
│   ├── seed_db.py               # Database seeder
│   └── *.pkl, *.csv, *.json     # Model files
│
├── Frontend (Enhanced)
│   ├── index_enhanced.html      # 5-tab interface
│   ├── style_enhanced.css       # Light/Dark themes
│   └── script_enhanced.js       # Full functionality
│
├── Original Files (Preserved)
│   ├── app.py, train_model.py
│   └── index.html, style.css, script.js
│
└── Configuration
    ├── requirements.txt         # Python dependencies
    └── README.md                # This file
```

---

## 🛠️ Technologies Used

### Backend
- **Flask** - Web framework
- **scikit-learn** - Machine learning
- **pandas** - Data manipulation
- **numpy** - Numerical computing
- **joblib** - Model serialization
- **reportlab** - PDF generation
- **SQLite** - Database

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling (Glassmorphism, animations)
- **JavaScript (ES6+)** - Interactivity
- **Chart.js** - Data visualization
- **jsPDF** - Client-side PDF

### ML Model
- **Random Forest Regressor** (200 trees)
- **StandardScaler** - Feature normalization
- **Cross-validation** - Performance validation

---

## 🔧 Configuration

### Environment Variables (Optional)
```bash
FLASK_ENV=development
FLASK_DEBUG=1
DATABASE_NAME=house_predictions.db
```

### Model Parameters
```python
RandomForestRegressor(
    n_estimators=200,
    max_depth=20,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42
)
```

---

## 📈 Comparison: Original vs Enhanced

| Feature | Original | Enhanced | Improvement |
|---------|----------|----------|-------------|
| ML Features | 7 | 18 | +157% |
| Training Samples | 1,000 | 5,000 | +400% |
| R² Score | 91.24% | 92.06% | +0.82pp |
| API Endpoints | 3 | 15+ | +400% |
| UI Tabs | 1 | 5 | +400% |
| Themes | 1 (Dark) | 2 (Dark/Light) | +100% |
| Database | ❌ | ✅ SQLite | New |
| Export | ❌ | ✅ PDF/CSV | New |
| Charts | ❌ | ✅ Chart.js | New |
| Mortgage Calc | ❌ | ✅ Full | New |

---

## 🚀 Deployment

### Local Development
```bash
python app_enhanced.py
# Server runs on http://localhost:5000
```

### Production (Example with Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app_enhanced:app
```

### Cloud Deployment
- **Render**: Connect GitHub repo, set build command
- **Heroku**: Use Procfile with gunicorn
- **AWS**: Deploy to EC2 or Elastic Beanstalk
- **Azure**: Use App Service

---

## 🐛 Troubleshooting

### Model Not Found
```
[WARNING] Enhanced model not found
```
**Solution:** Run `python train_model_enhanced.py`

### Database Errors
```
sqlite3.OperationalError: no such table
```
**Solution:** Database auto-initializes on first run. Restart server.

### CORS Issues
```
Access-Control-Allow-Origin error
```
**Solution:** CORS is enabled by default. Check API_BASE_URL in script_enhanced.js

### Port Already in Use
```
Address already in use
```
**Solution:** Change port in app_enhanced.py or kill existing process

---

## 📝 License

This project is for educational and demonstration purposes.

---

## 👨‍💻 Development

### Adding New Features

1. **Backend**: Add endpoint in `app_enhanced.py`
2. **Frontend**: Update `script_enhanced.js` with API call
3. **UI**: Modify `index_enhanced.html` and `style_enhanced.css`
4. **Database**: Update schema in `database.py` if needed

### Testing

```bash
# Test API endpoints
curl http://localhost:5000/api/metadata

# Test prediction
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d @test_data.json
```

---

## 🎯 Future Enhancements

- [ ] User authentication and accounts
- [ ] Real-time market data integration
- [ ] Map visualization with property locations
- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] Multiple ML model comparison
- [ ] Property image upload and analysis
- [ ] Neighborhood insights and trends

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the [API Documentation](#-api-documentation)
3. Examine server logs for errors

---

## 🎉 Acknowledgments

- **scikit-learn** for ML capabilities
- **Flask** for web framework
- **Chart.js** for beautiful visualizations
- **Inter font** by Rasmus Andersson

---

**Built with ❤️ using Python, Flask, and Modern Web Technologies**

*Last Updated: February 2026*
