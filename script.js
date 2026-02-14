/**
 * Enhanced House Price Predictor - Frontend Logic
 * Comprehensive features: tabs, theme switcher, charts, mortgage calculator, history, comparison
 */

// API Configuration
const API_BASE_URL = 'http://localhost:5000';

// State Management
let currentPredictionId = null;
let featureImportanceData = null;

// DOM Elements
const themeToggle = document.getElementById('theme-toggle');
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');
const predictionForm = document.getElementById('prediction-form');
const resultsCard = document.getElementById('results-card');
const loadingOverlay = document.getElementById('loading-overlay');
const toast = document.getElementById('toast');

// Range sliders
const distSchoolInput = document.getElementById('dist_school');
const distTransitInput = document.getElementById('dist_transit');
const distShoppingInput = document.getElementById('dist_shopping');

// ===================================
// Theme Switcher
// ===================================
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.body.className = `theme-${savedTheme}`;
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.body.classList.contains('theme-dark') ? 'dark' : 'light';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    document.body.className = `theme-${newTheme}`;
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
    showToast(`Switched to ${newTheme} mode`);
}

function updateThemeIcon(theme) {
    const icon = document.querySelector('.theme-icon');
    icon.textContent = theme === 'dark' ? '☀️' : '🌙';
}

themeToggle.addEventListener('click', toggleTheme);

// ===================================
// Tab Navigation
// ===================================
tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        switchTab(tabName);
    });
});

function switchTab(tabName) {
    // Update buttons
    tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update content
    tabContents.forEach(content => {
        content.classList.toggle('active', content.id === `tab-${tabName}`);
    });

    // Load data for specific tabs
    if (tabName === 'history') loadHistory();
    if (tabName === 'saved') loadSavedProperties();
}

// ===================================
// Range Slider Updates
// ===================================
distSchoolInput.addEventListener('input', (e) => {
    document.getElementById('dist-school-value').textContent = parseFloat(e.target.value).toFixed(1);
});

distTransitInput.addEventListener('input', (e) => {
    document.getElementById('dist-transit-value').textContent = parseFloat(e.target.value).toFixed(1);
});

distShoppingInput.addEventListener('input', (e) => {
    document.getElementById('dist-shopping-value').textContent = parseFloat(e.target.value).toFixed(1);
});

// ===================================
// Prediction Form
// ===================================
predictionForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    showLoading();
    resultsCard.style.display = 'none';

    const formData = collectFormData();

    try {
        const response = await fetch(`${API_BASE_URL}/api/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Prediction failed');
        }

        currentPredictionId = data.prediction_id;
        displayResults(data);
        await loadFeatureImportance();

    } catch (error) {
        console.error('Prediction error:', error);
        showToast(error.message || 'Failed to get prediction', 'error');
    } finally {
        hideLoading();
    }
});

function collectFormData() {
    const formData = {
        area: parseFloat(document.getElementById('area').value),
        bedrooms: parseInt(document.getElementById('bedrooms').value),
        bathrooms: parseInt(document.getElementById('bathrooms').value),
        property_type: parseInt(document.querySelector('input[name="property_type"]:checked').value),
        city: parseInt(document.getElementById('city').value),
        year_built: 2010,
        age: new Date().getFullYear() - 2010, // Backward compatibility for old app.py
        location_score: 8, // Default location score for old app.py
        has_pool: document.getElementById('has_pool').checked ? 1 : 0,
        has_basement: document.getElementById('has_basement').checked ? 1 : 0,
        has_garage: document.getElementById('has_garage').checked ? 1 : 0,
        has_garden: document.getElementById('has_garden').checked ? 1 : 0,
        parking_spaces: parseInt(document.getElementById('parking_spaces').value),
        renovated: document.getElementById('renovated').checked ? 1 : 0,
        dist_school: parseFloat(document.getElementById('dist_school').value),
        dist_transit: parseFloat(document.getElementById('dist_transit').value),
        dist_shopping: parseFloat(document.getElementById('dist_shopping').value),
        lot_size: parseFloat(document.getElementById('lot_size').value),
        num_floors: parseInt(document.getElementById('num_floors').value),
        floor_number: parseInt(document.getElementById('floor_number').value),
        property_name: document.getElementById('property_name').value || null
    };

    return formData;
}

function displayResults(data) {
    // Update price
    document.getElementById('predicted-price').textContent = data.formatted_price;
    document.getElementById('confidence-range').textContent =
        `${data.confidence_interval.formatted_lower} - ${data.confidence_interval.formatted_upper}`;

    // Show results card
    resultsCard.style.display = 'block';
    resultsCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

    showToast('Prediction complete!', 'success');
}

// ===================================
// Feature Importance Chart
// ===================================
async function loadFeatureImportance() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/feature-importance`);
        const data = await response.json();

        if (data.feature_importance) {
            featureImportanceData = data.feature_importance;
            renderFeatureImportanceChart();
        }
    } catch (error) {
        console.error('Failed to load feature importance:', error);
    }
}

function renderFeatureImportanceChart() {
    if (!featureImportanceData) return;

    const ctx = document.getElementById('importance-chart');
    if (!ctx) return;

    // Take top 10 features
    const top10 = featureImportanceData.slice(0, 10);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10.map(f => f.feature),
            datasets: [{
                label: 'Feature Importance',
                data: top10.map(f => f.importance),
                backgroundColor: 'rgba(102, 126, 234, 0.6)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Top 10 Most Important Features',
                    color: getComputedStyle(document.body).getPropertyValue('--text-primary')
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: getComputedStyle(document.body).getPropertyValue('--text-secondary') }
                },
                x: {
                    ticks: { color: getComputedStyle(document.body).getPropertyValue('--text-secondary') }
                }
            }
        }
    });
}

// ===================================
// Save Property
// ===================================
document.getElementById('save-property-btn').addEventListener('click', async () => {
    const name = prompt('Enter a name for this property configuration:');
    if (!name) return;

    const features = collectFormData();

    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/api/save-property`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, features })
        });

        const data = await response.json();

        if (response.ok) {
            showToast('Property saved successfully!', 'success');
        } else {
            throw new Error(data.error);
        }
    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        hideLoading();
    }
});

// ===================================
// History Management
// ===================================
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/history?limit=50`);
        const data = await response.json();

        const historyContent = document.getElementById('history-content');

        if (data.history && data.history.length > 0) {
            historyContent.innerHTML = data.history.map(item => `
                <div class="history-item card" style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <h4>${item.property_name || 'Unnamed Property'}</h4>
                            <p style="color: var(--text-secondary); font-size: 0.875rem;">
                                ${new Date(item.timestamp).toLocaleString()}
                            </p>
                            <p style="font-size: 1.5rem; font-weight: 700; margin-top: 0.5rem;">
                                $${item.predicted_price.toLocaleString()}
                            </p>
                        </div>
                        <button class="btn-secondary" onclick="deleteHistoryItem(${item.id})">Delete</button>
                    </div>
                </div>
            `).join('');
        } else {
            historyContent.innerHTML = '<p class="empty-state">No predictions yet</p>';
        }
    } catch (error) {
        console.error('Failed to load history:', error);
    }
}

async function deleteHistoryItem(id) {
    if (!confirm('Delete this prediction?')) return;

    try {
        await fetch(`${API_BASE_URL}/api/history/${id}`, { method: 'DELETE' });
        showToast('Prediction deleted', 'success');
        loadHistory();
    } catch (error) {
        showToast('Failed to delete', 'error');
    }
}

// ===================================
// Saved Properties
// ===================================
async function loadSavedProperties() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/saved-properties`);
        const data = await response.json();

        const savedContent = document.getElementById('saved-content');

        if (data.properties && data.properties.length > 0) {
            savedContent.innerHTML = data.properties.map(prop => `
                <div class="card" style="margin-bottom: 1rem;">
                    <h4>${prop.name}</h4>
                    <p style="color: var(--text-secondary); font-size: 0.875rem;">
                        Saved: ${new Date(prop.created_at).toLocaleDateString()}
                    </p>
                    <div style="display: flex; gap: 0.5rem; margin-top: 1rem;">
                        <button class="btn-secondary" onclick="loadProperty(${prop.id})">Load</button>
                        <button class="btn-secondary" onclick="deleteSavedProperty(${prop.id})">Delete</button>
                    </div>
                </div>
            `).join('');
        } else {
            savedContent.innerHTML = '<p class="empty-state">No saved properties yet</p>';
        }
    } catch (error) {
        console.error('Failed to load saved properties:', error);
    }
}

async function loadProperty(id) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/saved-properties/${id}`);
        const data = await response.json();

        if (data.features) {
            // Populate form with saved data
            Object.keys(data.features).forEach(key => {
                const element = document.getElementById(key);
                if (element) {
                    if (element.type === 'checkbox') {
                        element.checked = data.features[key] === 1;
                    } else if (element.type === 'radio') {
                        document.querySelector(`input[name="${key}"][value="${data.features[key]}"]`).checked = true;
                    } else {
                        element.value = data.features[key];
                    }
                }
            });

            switchTab('predict');
            showToast('Property loaded!', 'success');
        }
    } catch (error) {
        showToast('Failed to load property', 'error');
    }
}

async function deleteSavedProperty(id) {
    if (!confirm('Delete this saved property?')) return;

    try {
        await fetch(`${API_BASE_URL}/api/saved-properties/${id}`, { method: 'DELETE' });
        showToast('Property deleted', 'success');
        loadSavedProperties();
    } catch (error) {
        showToast('Failed to delete', 'error');
    }
}

// ===================================
// Mortgage Calculator
// ===================================
document.getElementById('calculate-mortgage-btn').addEventListener('click', () => {
    const loanAmount = parseFloat(document.getElementById('loan-amount').value);
    const downPayment = parseFloat(document.getElementById('down-payment').value);
    const interestRate = parseFloat(document.getElementById('interest-rate').value) / 100;
    const loanTerm = parseInt(document.getElementById('loan-term').value);

    const principal = loanAmount - downPayment;
    const monthlyRate = interestRate / 12;
    const numPayments = loanTerm * 12;

    // Calculate monthly payment
    const monthlyPayment = principal * (monthlyRate * Math.pow(1 + monthlyRate, numPayments)) /
        (Math.pow(1 + monthlyRate, numPayments) - 1);

    const totalPaid = monthlyPayment * numPayments;
    const totalInterest = totalPaid - principal;
    const totalCost = totalPaid + downPayment;

    // Display results
    document.getElementById('monthly-payment').textContent = `$${monthlyPayment.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
    document.getElementById('total-interest').textContent = `$${totalInterest.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
    document.getElementById('total-cost').textContent = `$${totalCost.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;

    document.getElementById('mortgage-results').style.display = 'block';
});

// ===================================
// Export Functions
// ===================================
document.getElementById('export-pdf-btn').addEventListener('click', async () => {
    if (!currentPredictionId) return;

    try {
        window.open(`${API_BASE_URL}/api/export/pdf/${currentPredictionId}`, '_blank');
        showToast('PDF export started', 'success');
    } catch (error) {
        showToast('Export failed', 'error');
    }
});

document.getElementById('export-csv-btn').addEventListener('click', async () => {
    try {
        window.open(`${API_BASE_URL}/api/export/csv`, '_blank');
        showToast('CSV export started', 'success');
    } catch (error) {
        showToast('Export failed', 'error');
    }
});

document.getElementById('share-btn').addEventListener('click', () => {
    const url = window.location.href;
    navigator.clipboard.writeText(url).then(() => {
        showToast('Link copied to clipboard!', 'success');
    });
});

// ===================================
// New Prediction Button
// ===================================
document.getElementById('new-prediction-btn').addEventListener('click', () => {
    resultsCard.style.display = 'none';
    predictionForm.scrollIntoView({ behavior: 'smooth' });
});

// ===================================
// TRENDS ANALYSIS (NEW)
// ===================================
document.getElementById('analyze-trends-btn')?.addEventListener('click', async () => {
    const propertyId = document.getElementById('trends-property-select').value;
    if (!propertyId) {
        showToast('Please select a property', 'error');
        return;
    }

    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/api/analyze-trends`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ property_id: parseInt(propertyId) })
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.error);

        document.getElementById('trends-results').style.display = 'block';
        document.getElementById('trend-direction').textContent =
            data.trend === 'increasing' ? '📈 Increasing' : '📊 Stable';

        if (data.future_predictions && data.future_predictions.length > 0) {
            const lastPrediction = data.future_predictions[data.future_predictions.length - 1];
            document.getElementById('trend-projection').textContent =
                `$${lastPrediction.predicted_price.toLocaleString()}`;
        }

        renderTrendsChart(data);
        showToast('Trends analyzed successfully!', 'success');
    } catch (error) {
        showToast(error.message || 'Failed to analyze trends', 'error');
    } finally {
        hideLoading();
    }
});

function renderTrendsChart(data) {
    const ctx = document.getElementById('trends-chart');
    if (!ctx) return;

    const labels = data.history.map((h, i) => `Point ${i + 1}`);
    const historicalPrices = data.history.map(h => h.price);
    const futureLabels = data.future_predictions.map(p => `Month +${p.month}`);
    const futurePrices = data.future_predictions.map(p => p.predicted_price);

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: [...labels, ...futureLabels],
            datasets: [{
                label: 'Historical Price',
                data: [...historicalPrices, ...Array(futureLabels.length).fill(null)],
                borderColor: 'rgba(102, 126, 234, 1)',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4
            }, {
                label: 'Projected Price',
                data: [...Array(labels.length).fill(null), ...futurePrices],
                borderColor: 'rgba(118, 75, 162, 1)',
                backgroundColor: 'rgba(118, 75, 162, 0.1)',
                borderDash: [5, 5],
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { title: { display: true, text: 'Price Trends & 12-Month Projection' } }
        }
    });
}

// ===================================
// ROI CALCULATOR (NEW)
// ===================================
document.getElementById('calculate-roi-btn')?.addEventListener('click', async () => {
    const formData = {
        purchase_price: parseFloat(document.getElementById('roi-purchase-price').value),
        down_payment_pct: parseFloat(document.getElementById('roi-down-payment').value),
        interest_rate: parseFloat(document.getElementById('roi-interest-rate').value),
        loan_term_years: parseInt(document.getElementById('roi-loan-term').value),
        monthly_rent: parseFloat(document.getElementById('roi-monthly-rent').value),
        annual_appreciation: parseFloat(document.getElementById('roi-appreciation').value)
    };

    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/api/calculate-roi`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.error);

        document.getElementById('roi-monthly-payment').textContent = `$${data.loan_details.monthly_payment.toLocaleString()}`;
        document.getElementById('roi-monthly-cashflow').textContent = `$${data.cash_flow.monthly.toLocaleString()}`;
        document.getElementById('roi-coc-return').textContent = `${data.metrics.cash_on_cash_return.toFixed(2)}%`;
        document.getElementById('roi-cap-rate').textContent = `${data.metrics.cap_rate.toFixed(2)}%`;

        const projectionsHTML = data.projections.map(p => `
            <div class="mortgage-summary" style="margin-bottom: 1rem;">
                <h4>${p.years} Year Projection</h4>
                <div class="mortgage-item">
                    <span class="mortgage-label">Property Value</span>
                    <span class="mortgage-value">$${p.property_value.toLocaleString()}</span>
                </div>
                <div class="mortgage-item">
                    <span class="mortgage-label">Equity</span>
                    <span class="mortgage-value">$${p.equity.toLocaleString()}</span>
                </div>
                <div class="mortgage-item">
                    <span class="mortgage-label">ROI</span>
                    <span class="mortgage-value">${p.roi_percentage.toFixed(2)}%</span>
                </div>
            </div>
        `).join('');

        document.getElementById('roi-projections').innerHTML = projectionsHTML;
        document.getElementById('roi-results').style.display = 'block';
        showToast('ROI calculated successfully!', 'success');
    } catch (error) {
        showToast(error.message || 'Failed to calculate ROI', 'error');
    } finally {
        hideLoading();
    }
});

// ===================================
// ALERTS MANAGEMENT (NEW)
// ===================================
document.getElementById('create-alert-btn')?.addEventListener('click', async () => {
    const propertyId = document.getElementById('alert-property-select').value;
    const targetPrice = parseFloat(document.getElementById('alert-target-price').value);
    const condition = document.getElementById('alert-condition').value;

    if (!propertyId || !targetPrice) {
        showToast('Please fill in all fields', 'error');
        return;
    }

    try {
        showLoading();
        const response = await fetch(`${API_BASE_URL}/api/alerts`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ property_id: parseInt(propertyId), target_price: targetPrice, condition: condition })
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.error);

        showToast(data.message, 'success');
        document.getElementById('alert-target-price').value = '';
        loadAlerts();
    } catch (error) {
        showToast(error.message || 'Failed to create alert', 'error');
    } finally {
        hideLoading();
    }
});

async function loadAlerts() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/alerts`);
        const data = await response.json();
        const alertsContent = document.getElementById('alerts-content');

        if (data.alerts && data.alerts.length > 0) {
            alertsContent.innerHTML = data.alerts.map(alert => `
                <div class="card" style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h4>Property ID: ${alert.property_id}</h4>
                            <p>Alert when price is <strong>${alert.condition}</strong> $${alert.target_price.toLocaleString()}</p>
                            <p style="color: var(--text-secondary); font-size: 0.875rem;">
                                Created: ${new Date(alert.created_at).toLocaleDateString()}
                            </p>
                        </div>
                        <button class="btn-secondary" onclick="deleteAlert(${alert.id})">Delete</button>
                    </div>
                </div>
            `).join('');
        } else {
            alertsContent.innerHTML = '<p class="empty-state">No alerts yet</p>';
        }
    } catch (error) {
        console.error('Failed to load alerts:', error);
    }
}

async function deleteAlert(id) {
    if (!confirm('Delete this alert?')) return;
    try {
        await fetch(`${API_BASE_URL}/api/alerts/${id}`, { method: 'DELETE' });
        showToast('Alert deleted', 'success');
        loadAlerts();
    } catch (error) {
        showToast('Failed to delete alert', 'error');
    }
}

async function loadPropertyDropdowns() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/saved-properties`);
        const data = await response.json();

        if (data.properties && data.properties.length > 0) {
            const options = data.properties.map(p => `<option value="${p.id}">${p.name}</option>`).join('');
            const trendsSelect = document.getElementById('trends-property-select');
            const alertSelect = document.getElementById('alert-property-select');
            if (trendsSelect) trendsSelect.innerHTML += options;
            if (alertSelect) alertSelect.innerHTML += options;
        }
    } catch (error) {
        console.error('Failed to load properties:', error);
    }
}

// ===================================
// Utility Functions
// ===================================
function showLoading() {
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

function showToast(message, type = 'info') {
    toast.textContent = message;
    toast.className = `toast show ${type}`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// ===================================
// Initialize
// ===================================
window.addEventListener('load', () => {
    initTheme();
    loadPropertyDropdowns();
    loadHistory();
    console.log('Enhanced House Price Predictor loaded');
});
