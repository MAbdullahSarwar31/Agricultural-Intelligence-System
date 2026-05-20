# 🌾 Smart Agriculture Decision Support System (SADSS)

> An AI-powered crop recommendation, soil segmentation, and yield prediction
> system built with Python, scikit-learn, and Tkinter.
> **Bahria University OEL | Course: Artificial Intelligence | BSE-6 A/B**
> **Instructor: Engr. Saad Mazhar Khan**

---

## 📊 Key Results

| Model | Task | Key Metric |
|---|---|---|
| Decision Tree (GridSearchCV) | Crop Recommendation | **Accuracy: 98.18%** |
| Decision Tree (GridSearchCV) | Crop Recommendation | Macro Precision: 98.30% |
| Decision Tree (GridSearchCV) | Crop Recommendation | Macro Recall: 98.18% |
| KMeans (Silhouette-optimal) | Soil Segmentation | **Best K=8, Silhouette=0.3411** |
| Linear Regression | Yield Prediction | **R²=0.9653, RMSE=0.2771 t/ha** |
| Linear Regression | Yield Prediction | MAE=0.2197 t/ha |

> **GridSearchCV Best Params:** `criterion=gini`, `max_depth=15`, `min_samples_split=5`
> **Best CV Accuracy:** 98.52% (5-fold cross-validation)

---

## 📁 Project Structure

```
smart_agri_dss/
├── data/
│   └── Crop_recommendation.csv          ← Kaggle dataset (place here)
├── models/
│   ├── decision_tree.pkl
│   ├── kmeans.pkl
│   ├── linear_regression.pkl
│   ├── scaler.pkl
│   └── label_encoder.pkl
├── results/
│   ├── feature_importance.png
│   ├── silhouette_scores.png
│   ├── cluster_scatter.png
│   ├── regression_actual_vs_predicted.png
│   ├── regression_residuals.png
│   ├── confusion_matrix.png
│   └── metrics.txt
├── src/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── models.py
│   └── gui.py
├── report/
│   └── SADSS_IEEE_Report.pdf
├── main.py
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone
```bash
git clone https://github.com/<username>/smart_agri_dss.git
cd smart_agri_dss
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Download dataset
Place `Crop_recommendation.csv` from Kaggle into the `data/` folder.

**Link:** https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset

### 4. Train models & launch Web Dashboard
```bash
python main.py
```

The system automatically trains all models on first run, then spins up the local Flask server and **automatically opens the interactive dashboard in your web browser** at `http://127.0.0.1:5000/`.

### Optional flags
```bash
python main.py --train       # Force retrain even if models exist
python main.py --validate    # Run accuracy validation only (asserts >= 95%)
python main.py --legacy-gui  # Launches the older Tkinter GUI interface
```

---

## 📐 Data Dictionary

| Column      | Unit / Domain               | Agronomic Meaning                         |
|-------------|-----------------------------|--------------------------------------------|
| N           | kg/ha (0–140)               | Nitrogen content ratio in soil            |
| P           | kg/ha (5–145)               | Phosphorous content ratio in soil         |
| K           | kg/ha (5–205)               | Potassium content ratio in soil           |
| temperature | °C (8.8–43.7)               | Average ambient temperature               |
| humidity    | % (14.3–99.98)              | Relative humidity                         |
| ph          | pH units (3.5–9.94)         | Soil pH level                             |
| rainfall    | mm (20.2–298.6)             | Annual rainfall                           |
| label       | string (22 crop types)      | Target crop recommendation (output)       |

**Dataset:** 2200 rows × 8 columns | 22 crop classes (100 samples each)
**Source:** Atharva Ingle, Kaggle Crop Recommendation Dataset

---

## 🧠 Preprocessing Rationale

### StandardScaler
KMeans uses Euclidean distance (scale-sensitive). Without scaling, a feature
with large range (e.g., K: 5–205 kg/ha) dominates distance calculations over
a feature with a small range (e.g., pH: 3.5–9.94). StandardScaler normalizes
each feature to zero mean and unit variance, ensuring equal contribution.
Applied uniformly across all models for consistency.

### Winsorization (IQR method, no row deletion)
Clips outlier values to `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]` instead of deleting
rows. Preserves the full 2200-sample dataset while preventing extreme values
from distorting KMeans centroids and regression coefficient estimates. After
Winsorization, the original `(2200, 8)` shape is maintained — zero synthetic
rows are added to the dataset.

### Stratified 80/20 Split
Ensures all 22 crop classes appear proportionally in both train (1760 samples)
and test (440 samples) sets. Prevents class imbalance artifacts in evaluation.

---

## 🖥️ Interactive Dashboards (Web & Legacy)

### 🌾 Premium Web Dashboard v2.0 (Primary)
The primary interface is a production-grade, single-page Agronomic Intelligence Dashboard built with a modern color palette, micro-interactions, responsive grids, and real-time Chart.js horizontal confidence graphs. It features:
* **Agronomic Control Telemetry**: Synced range sliders and number boxes for bidirectional fine-tuning.
* **Unified Inference Cards**: Displays the **Crop Recommendation**, **Soil Segment (KMeans)**, and **Forecasted Yield (Linear Regression)** *simultaneously* on a single dashboard screen to save time and eliminate screen toggling!
* **Diagnostic Reports Console**: Instantly expands to show high-resolution matplotlib statistical reports.

### 🖥️ Legacy Tkinter GUI (Accessible via `--legacy-gui`)
An older desktop interface containing the following tab structures:

| Tab | Description |
|-----|-------------|
| 🌾 Crop Recommendation | Input 7 parameters → Predicts crop + shows confidence bar chart |
| 🗺 Soil Clustering | Input parameters → Assigns profile to KMeans cluster |
| 📈 Yield Prediction | Input parameters → Predicts yield in tonnes/ha |
| 📊 Visualizations | Scrollable gallery of all 6 result PNGs |

---

## 📈 Visual Results

The following plots are generated automatically during training and saved to `results/`:

- **Feature Importance** — which soil/climate features drive crop decisions
- **Confusion Matrix** — per-class prediction accuracy across 22 crops
- **Silhouette Scores** — optimal cluster number selection (K=8)
- **Cluster Scatter (PCA)** — 2D projection of 8 soil profile clusters
- **Actual vs Predicted** — linear regression fit quality (R²=0.9653)
- **Residual Analysis** — residual distribution and homoscedasticity check

---

## 🧪 Model Details

### Model A — Decision Tree Classifier
- **Algorithm:** `sklearn.tree.DecisionTreeClassifier`
- **Hyperparameter tuning:** 5-fold GridSearchCV over 30 parameter combinations
- **Best params:** `criterion=gini`, `max_depth=15`, `min_samples_split=5`
- **Test accuracy:** 98.18% (threshold: ≥95%)

### Model B — KMeans Clustering
- **Algorithm:** `sklearn.cluster.KMeans`
- **K selection:** Silhouette score maximization over K=2..8
- **Optimal K:** 8 (Silhouette=0.3411)
- **Note:** "KNN Clustering" in the OEL specification refers to K-Means (unsupervised), not K-Nearest Neighbors (supervised classifier).

### Model C — Linear Regression
- **Algorithm:** `sklearn.linear_model.LinearRegression`
- **Target:** Synthetic yield variable (t/ha) derived from domain-informed formula
- **R²:** 0.9653 | **RMSE:** 0.2771 t/ha | **MAE:** 0.2197 t/ha
- **Note:** The original dataset has no yield column; yield is engineered from soil science principles (N, P, K, temperature, humidity, pH, rainfall coefficients with Gaussian noise σ=0.25 t/ha).

---

## 📄 Dependencies

```
pandas==2.2.2
numpy==1.26.4
scikit-learn==1.4.2
matplotlib==3.8.4
seaborn==0.13.2
joblib==1.4.2
Pillow==10.3.0
```
> Tkinter ships with CPython and is not listed in requirements.txt.

---

## 🎓 Academic Context

| Field | Detail |
|-------|--------|
| University | Bahria University, Islamabad, Pakistan |
| Department | Software Engineering |
| Course | Artificial Intelligence |
| Section | BSE-6 A/B |
| Instructor | Engr. Saad Mazhar Khan |
| Type | Open-Ended Lab (OEL) |

---

## 📄 License

MIT License — free to use for academic and personal projects.
