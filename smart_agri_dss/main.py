"""
main.py
Smart Agriculture Decision Support System
Bahria University OEL | Artificial Intelligence

Run:
    python main.py          -- trains models (if needed) then launches GUI
    python main.py --train  -- forces retraining even if models exist
    python main.py --validate -- runs accuracy validation only
"""

import os
import sys

# Force UTF-8 output on Windows to avoid cp1252 emoji encoding errors
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def ensure_dirs():
    """Create all required directories if they do not already exist."""
    for d in ['data', 'models', 'results', 'src', 'report']:
        os.makedirs(d, exist_ok=True)


def train_pipeline():
    """Run the full preprocessing + model-training pipeline."""
    from src.preprocessing import PreprocessingPipeline
    from src.models import ModelTrainer

    print("=" * 60)
    print("  SADSS - Training Pipeline")
    print("=" * 60)

    pipeline = PreprocessingPipeline('data/Crop_recommendation.csv')
    data = pipeline.run()

    trainer = ModelTrainer(data)
    trainer.train_decision_tree()
    trainer.train_kmeans()
    trainer.train_linear_regression()

    print("\n" + "=" * 60)
    print("  [OK] All models trained and serialized to models/")
    print("  [OK] All plots saved to results/")
    print("=" * 60)


def validate_results():
    """Assert accuracy >= 95% and all required output files exist."""
    import joblib
    from sklearn.metrics import accuracy_score

    print("\n" + "=" * 60)
    print("  SADSS - Validation Suite")
    print("=" * 60)

    # Load artefacts
    dt     = joblib.load('models/decision_tree.pkl')
    scaler = joblib.load('models/scaler.pkl')
    le     = joblib.load('models/label_encoder.pkl')

    # Reload test data through the same pipeline
    from src.preprocessing import PreprocessingPipeline
    pipeline = PreprocessingPipeline('data/Crop_recommendation.csv')
    data     = pipeline.run()

    y_pred = dt.predict(data['X_test'])
    acc    = accuracy_score(data['y_test'], y_pred)

    print(f"\n  Decision Tree Test Accuracy : {acc * 100:.2f}%")
    assert acc >= 0.95, (
        f"[FAIL] Accuracy {acc:.4f} < 0.95 threshold. "
        "Re-tune GridSearchCV or check the dataset."
    )
    print("  [PASS] Accuracy threshold >= 95%")

    # Check all result plots
    required_plots = [
        'results/feature_importance.png',
        'results/silhouette_scores.png',
        'results/cluster_scatter.png',
        'results/regression_actual_vs_predicted.png',
        'results/regression_residuals.png',
        'results/confusion_matrix.png',
    ]
    for path in required_plots:
        assert os.path.exists(path), f"[FAIL] Missing: {path}"
        print(f"  [OK] {path}")

    # Check all model files
    required_models = [
        'models/decision_tree.pkl',
        'models/kmeans.pkl',
        'models/linear_regression.pkl',
        'models/scaler.pkl',
        'models/label_encoder.pkl',
    ]
    for path in required_models:
        assert os.path.exists(path), f"[FAIL] Missing: {path}"
        print(f"  [OK] {path}")

    print("\n  [PASS] ALL VALIDATION CHECKS PASSED")
    print("=" * 60 + "\n")


def launch_gui_legacy():
    """Launch the legacy Tkinter GUI."""
    print("  Launching legacy Tkinter GUI...\n")
    from src.gui import SmartAgriGUI
    app = SmartAgriGUI()
    app.mainloop()


def launch_web_dashboard():
    """Launch the production-ready Flask Web Dashboard."""
    print("  Spinning up production-ready Flask Web Dashboard...\n")
    from app import app as flask_app, load_ml_models, open_browser
    import threading
    
    # Pre-load ML models
    load_ml_models()
    
    # Start auto-browser-opener thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run the Flask server
    flask_app.run(host='127.0.0.1', port=5000, debug=False)


if __name__ == '__main__':
    ensure_dirs()

    force_train = '--train'      in sys.argv
    validate    = '--validate'   in sys.argv
    legacy_gui  = '--legacy-gui' in sys.argv

    if validate:
        validate_results()
        sys.exit(0)

    models_missing = not all(
        os.path.exists(p) for p in [
            'models/decision_tree.pkl',
            'models/kmeans.pkl',
            'models/linear_regression.pkl',
            'models/scaler.pkl',
            'models/label_encoder.pkl',
        ]
    )

    if models_missing or force_train:
        if not os.path.exists('data/Crop_recommendation.csv'):
            print("=" * 60)
            print("  [ERROR] Dataset not found!")
            print("=" * 60)
            print("\n  Please download the Crop Recommendation dataset from Kaggle:")
            print("  https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset")
            print("\n  Save the CSV as:  data/Crop_recommendation.csv")
            print("\n  Then re-run:  python main.py\n")
            sys.exit(1)

        print("  No trained models found (or --train flag used).")
        print("  Running training pipeline...\n")
        train_pipeline()
        print()
        validate_results()

    if legacy_gui:
        launch_gui_legacy()
    else:
        launch_web_dashboard()

