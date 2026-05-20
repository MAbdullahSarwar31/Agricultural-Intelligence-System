"""
app.py
Smart Agriculture Decision Support System (SADSS)
Bahria University OEL | Course: Artificial Intelligence

Flask backend server running the production ML inference engine.
"""

import os
import sys
import threading
import webbrowser
import time
import numpy as np
import pandas as pd
import joblib
from flask import Flask, render_template, request, jsonify, send_from_directory

base_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, 
            static_folder=os.path.join(base_dir, 'static'), 
            template_folder=os.path.join(base_dir, 'templates'))

# Lazily load ML models to guarantee fast startup with absolute path resolution
MODELS_DIR = os.path.join(base_dir, 'models')
RESULTS_DIR = os.path.join(base_dir, 'results')
DATASET_PATH = os.path.join(base_dir, 'data', 'Crop_recommendation.csv')


_models_loaded = False
dt_model = None
kmeans_model = None
lr_model = None
pca_model = None
scaler = None
label_encoder = None
crop_optimal_ranges = {}

def load_ml_models():
    global dt_model, kmeans_model, lr_model, pca_model, scaler, label_encoder, _models_loaded, crop_optimal_ranges
    if not _models_loaded:
        try:
            dt_model = joblib.load(os.path.join(MODELS_DIR, 'decision_tree.pkl'))
            kmeans_model = joblib.load(os.path.join(MODELS_DIR, 'kmeans.pkl'))
            lr_model = joblib.load(os.path.join(MODELS_DIR, 'linear_regression.pkl'))
            pca_model = joblib.load(os.path.join(MODELS_DIR, 'pca.pkl'))
            scaler = joblib.load(os.path.join(MODELS_DIR, 'scaler.pkl'))
            label_encoder = joblib.load(os.path.join(MODELS_DIR, 'label_encoder.pkl'))
            
            # Load the Kaggle dataset to extract real-world optimal ranges for all 22 crops
            if os.path.exists(DATASET_PATH):
                df = pd.read_csv(DATASET_PATH)
                for crop_name, group in df.groupby('label'):
                    crop_optimal_ranges[crop_name.capitalize()] = {
                        col: {
                            "min": float(group[col].min()),
                            "max": float(group[col].max()),
                            "mean": float(group[col].mean())
                        } for col in FEATURE_COLS
                    }
                print(f"[API] Successfully indexed real-world profiles for {len(crop_optimal_ranges)} crops.")
            else:
                print(f"[WARNING] Dataset not found at {DATASET_PATH}. Dynamic advisor features may run in fallback mode.", file=sys.stderr)
            
            _models_loaded = True
        except Exception as e:
            print(f"Error loading machine learning models: {e}", file=sys.stderr)
            raise e

FEATURE_COLS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']

def get_cluster_interpretation(cluster_id):
    """Generate dynamic agronomic interpretation for a specific K-Means cluster center."""
    try:
        # Get cluster center in original scale
        centers_orig = scaler.inverse_transform(kmeans_model.cluster_centers_)
        center_row = dict(zip(FEATURE_COLS, centers_orig[cluster_id]))
        
        # Build description
        parts = []
        N = center_row['N']
        P = center_row['P']
        K = center_row['K']
        T = center_row['temperature']
        H = center_row['humidity']
        ph = center_row['ph']
        R = center_row['rainfall']

        # Nitrogen
        if N >= 80:
            parts.append("Nitrogen-rich")
        elif N <= 30:
            parts.append("Nitrogen-poor")
        else:
            parts.append("Moderate Nitrogen")

        # Phosphorous / Potassium
        if P >= 80:
            parts.append("High Phosphorous")
        if K >= 120:
            parts.append("High Potassium")
        elif K <= 40:
            parts.append("Low Potassium")

        # Temperature
        if T >= 35:
            parts.append("Hot climate")
        elif T <= 15:
            parts.append("Cool climate")
        else:
            parts.append("Temperate climate")

        # Humidity
        if H >= 75:
            parts.append("High humidity")
        elif H <= 45:
            parts.append("Low humidity")

        # pH
        if ph < 5.5:
            parts.append("Acidic soil")
        elif ph > 7.5:
            parts.append("Alkaline soil")
        else:
            parts.append("Neutral pH")

        # Rainfall
        if R >= 180:
            parts.append("High rainfall")
        elif R <= 70:
            parts.append("Low rainfall")
        else:
            parts.append("Moderate rainfall")

        # Dynamically predict the optimal crop for this cluster center using our trained Decision Tree!
        try:
            center_orig_arr = np.array([N, P, K, T, H, ph, R]).reshape(1, -1)
            center_scaled = scaler.transform(center_orig_arr)
            center_pred_idx = dt_model.predict(center_scaled)[0]
            center_crop = label_encoder.inverse_transform([center_pred_idx])[0].capitalize()
            hint = f"Optimal Crop: {center_crop}"
        except Exception:
            from src.models import _suggest_crops
            center_series = pd.Series(center_row)
            hint = f"Optimal Crop: {_suggest_crops(center_series)}"
        
        return {
            "description": ", ".join(parts),
            "hint": hint,
            "center": {k: round(float(v), 2) for k, v in center_row.items()}
        }
    except Exception as e:
        print(f"Error in cluster interpretation: {e}")
        return {"description": "Standard agricultural soil profile", "hint": "Suitable for mixed crops", "center": {}}

def generate_expert_advice(inputs, optimal):
    """Generate custom agronomic advisory guidelines by comparing actual parameters to crop-optimal targets."""
    advice = []
    
    # 1. Nitrogen
    actual_N = inputs[0]
    opt_N = optimal['N']
    if actual_N < opt_N['min']:
        diff = opt_N['mean'] - actual_N
        advice.append({
            "parameter": "Nitrogen (N)",
            "status": "deficient",
            "message": f"Nitrogen is deficient at {actual_N} kg/ha. Apply organic compost or urea fertilizer to add approx. {diff:.1f} kg/ha to reach optimal levels.",
            "color": "#d90429"
        })
    elif actual_N > opt_N['max']:
        advice.append({
            "parameter": "Nitrogen (N)",
            "status": "excessive",
            "message": f"Nitrogen is high ({actual_N} kg/ha). Reduce nitrogenous fertilizers to prevent vegetative growth scaling at the cost of yield.",
            "color": "#ffb703"
        })
    else:
        advice.append({
            "parameter": "Nitrogen (N)",
            "status": "optimal",
            "message": f"Nitrogen is perfectly balanced at {actual_N} kg/ha for this crop. Maintain current practices.",
            "color": "#2d6a4f"
        })

    # 2. Phosphorous
    actual_P = inputs[1]
    opt_P = optimal['P']
    if actual_P < opt_P['min']:
        diff = opt_P['mean'] - actual_P
        advice.append({
            "parameter": "Phosphorous (P)",
            "status": "deficient",
            "message": f"Phosphorous is low ({actual_P} kg/ha). Apply Diammonium Phosphate (DAP) or bone meal to boost root expansion.",
            "color": "#d90429"
        })
    elif actual_P > opt_P['max']:
        advice.append({
            "parameter": "Phosphorous (P)",
            "status": "excessive",
            "message": f"Phosphorous is elevated ({actual_P} kg/ha). High P can inhibit zinc and iron absorption in crops.",
            "color": "#ffb703"
        })
    else:
        advice.append({
            "parameter": "Phosphorous (P)",
            "status": "optimal",
            "message": f"Phosphorous is optimal ({actual_P} kg/ha) supporting healthy flower/fruit development.",
            "color": "#2d6a4f"
        })

    # 3. Potassium
    actual_K = inputs[2]
    opt_K = optimal['K']
    if actual_K < opt_K['min']:
        diff = opt_K['mean'] - actual_K
        advice.append({
            "parameter": "Potassium (K)",
            "status": "deficient",
            "message": f"Potassium is low ({actual_K} kg/ha). Apply Muriate of Potash (MOP) to improve crop disease resistance.",
            "color": "#d90429"
        })
    elif actual_K > opt_K['max']:
        advice.append({
            "parameter": "Potassium (K)",
            "status": "excessive",
            "message": f"Potassium is excessive ({actual_K} kg/ha). May result in salt stress in sensitive crop structures.",
            "color": "#ffb703"
        })
    else:
        advice.append({
            "parameter": "Potassium (K)",
            "status": "optimal",
            "message": f"Potassium is ideal ({actual_K} kg/ha), improving moisture retention and cellular cell walls.",
            "color": "#2d6a4f"
        })

    # 4. Soil pH
    actual_ph = inputs[5]
    opt_ph = optimal['ph']
    if actual_ph < opt_ph['min']:
        advice.append({
            "parameter": "Soil pH",
            "status": "acidic",
            "message": f"Soil is too acidic ({actual_ph}). Apply agricultural lime (calcium carbonate) to raise pH toward the optimal range of {opt_ph['min']:.1f} - {opt_ph['max']:.1f}.",
            "color": "#d90429"
        })
    elif actual_ph > opt_ph['max']:
        advice.append({
            "parameter": "Soil pH",
            "status": "alkaline",
            "message": f"Soil is too alkaline ({actual_ph}). Apply agricultural sulfur or peat moss to lower pH closer to the target zone.",
            "color": "#d90429"
        })
    else:
        advice.append({
            "parameter": "Soil pH",
            "status": "optimal",
            "message": f"Soil pH is perfect ({actual_ph}), promoting excellent macronutrient availability.",
            "color": "#2d6a4f"
        })

    # 5. Climate Factors (Rainfall / Water)
    actual_R = inputs[6]
    opt_R = optimal['rainfall']
    if actual_R < opt_R['min']:
        diff = opt_R['mean'] - actual_R
        advice.append({
            "parameter": "Water Availability",
            "status": "dry",
            "message": f"Annual rainfall ({actual_R} mm) is below optimal. Supplemental irrigation of approx. {diff:.1f} mm is required to prevent water stress.",
            "color": "#ffb703"
        })
    elif actual_R > opt_R['max']:
        advice.append({
            "parameter": "Water Availability",
            "status": "flooded",
            "message": f"Rainfall level ({actual_R} mm) is high. Ensure robust field drainage channels to prevent root rot or fungal disease.",
            "color": "#ffb703"
        })
    else:
        advice.append({
            "parameter": "Water Availability",
            "status": "optimal",
            "message": "Water availability and precipitation indices match optimal requirements perfectly.",
            "color": "#2d6a4f"
        })

    return advice

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        load_ml_models()
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "No input JSON data provided"}), 400

        # Extract features and validate
        inputs = []
        for col in FEATURE_COLS:
            if col not in data:
                return jsonify({"status": "error", "message": f"Missing input parameter: {col}"}), 400
            try:
                inputs.append(float(data[col]))
            except ValueError:
                return jsonify({"status": "error", "message": f"Invalid numerical value for: {col}"}), 400

        X_raw = np.array(inputs).reshape(1, -1)
        
        # Scale inputs using the fitted StandardScaler
        X_scaled = scaler.transform(X_raw)

        # 1. CROP RECOMMENDATION (Decision Tree)
        pred_idx = dt_model.predict(X_scaled)[0]
        primary_crop = label_encoder.inverse_transform([pred_idx])[0]
        primary_crop_cap = primary_crop.capitalize()
        
        # Get probability/confidence of the recommended crop
        proba = dt_model.predict_proba(X_scaled)[0]
        confidence_pct = round(float(proba[pred_idx]) * 100, 2)
        
        # Guarantee only ONE recommended crop is returned to resolve user feedback
        top_predictions = [{
            "crop": primary_crop_cap,
            "probability": confidence_pct
        }]

        # Get optimal agronomic profiles from indexed CSV data
        optimal_profile = crop_optimal_ranges.get(primary_crop_cap, {})
        
        # Fallback profile if dataset is not indexed
        if not optimal_profile:
            optimal_profile = {
                col: {"min": float(X_raw[0, i] * 0.8), "max": float(X_raw[0, i] * 1.2), "mean": float(X_raw[0, i])}
                for i, col in enumerate(FEATURE_COLS)
            }

        # Generate expert advisory guidelines based on crop optimal range
        expert_advice = generate_expert_advice(inputs, optimal_profile)

        # 2. SOIL SEGMENTATION (K-Means Clustering)
        cluster_id = int(kmeans_model.predict(X_scaled)[0])
        cluster_info = get_cluster_interpretation(cluster_id)
        
        # Project scaled inputs to 2D PCA coordinates for interactive front-end mapping
        X_pca = pca_model.transform(X_scaled)[0]
        pc1 = float(X_pca[0])
        pc2 = float(X_pca[1])

        # 3. YIELD FORECASTING (Linear Regression)
        predicted_yield = float(lr_model.predict(X_scaled)[0])
        
        # Calculate regression feature contributions for dynamic explainable attribution
        coefficients = lr_model.coef_
        intercept = float(lr_model.intercept_)
        contributions = {}
        for i, col in enumerate(FEATURE_COLS):
            contributions[col] = float(coefficients[i] * X_scaled[0, i])
        
        # Clip to domain boundaries [0.5, 9.0] t/ha
        predicted_yield = max(0.5, min(9.0, predicted_yield))

        # Dynamic yield category
        if predicted_yield >= 6.5:
            yield_rating = "Excellent Yield Potential"
            yield_color = "#2d6a4f"
        elif predicted_yield >= 4.0:
            yield_rating = "High Yield Potential"
            yield_color = "#52b788"
        elif predicted_yield >= 2.0:
            yield_rating = "Moderate Yield Potential"
            yield_color = "#ffb703"
        else:
            yield_rating = "Low Yield Potential"
            yield_color = "#d90429"

        return jsonify({
            "status": "success",
            "crop_recommendation": {
                "primary": primary_crop_cap,
                "top_predictions": top_predictions,
                "optimal_profile": optimal_profile,
                "expert_advice": expert_advice
            },
            "soil_segmentation": {
                "cluster": cluster_id,
                "description": cluster_info["description"],
                "hint": cluster_info["hint"],
                "center": cluster_info["center"],
                "pc1": pc1,
                "pc2": pc2
            },
            "yield_forecasting": {
                "yield_val": round(predicted_yield, 2),
                "rating": yield_rating,
                "color": yield_color,
                "contributions": {k: round(v, 4) for k, v in contributions.items()},
                "intercept": round(intercept, 4)
            }
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": f"Prediction server error: {str(e)}"}), 500

@app.route('/results/<path:filename>')
def serve_results(filename):
    return send_from_directory(RESULTS_DIR, filename)

def open_browser():
    # Wait for the local server to spin up completely before launching browser
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000/')

if __name__ == '__main__':
    # Guarantee that the models are loaded before starting
    load_ml_models()
    
    # Run the browser launch in a concurrent background thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    print("\n" + "=" * 60)
    print("  🌾 SADSS v2.0 - PRODUCTION AGRONOMICS DASHBOARD STARTING 🌾")
    print("  Server active at : http://127.0.0.1:5000/")
    print("=" * 60 + "\n")
    
    app.run(host='127.0.0.1', port=5000, debug=False)
