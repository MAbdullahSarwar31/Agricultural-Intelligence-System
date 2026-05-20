"""
src/preprocessing.py
Smart Agriculture Decision Support System
Bahria University OEL | Artificial Intelligence

PreprocessingPipeline: loads the Crop Recommendation dataset, applies
IQR-Winsorization, encodes the target, scales features with StandardScaler,
and returns stratified train/test splits.
"""

import os
import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split


FEATURE_COLS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']


def winsorize_iqr(series: pd.Series) -> pd.Series:
    """Clip values to [Q1 - 1.5*IQR, Q3 + 1.5*IQR] — no rows deleted."""
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    return series.clip(lower=lower, upper=upper)


class PreprocessingPipeline:
    """
    End-to-end preprocessing for the Crop Recommendation dataset.

    Steps
    -----
    1. Load & validate (shape 2200 × 8)
    2. Missing-value imputation via column median
    3. Outlier treatment via IQR Winsorization (no row deletion)
    4. Target label encoding (LabelEncoder)
    5. Feature scaling (StandardScaler fit on training set only)
    6. Stratified 80/20 train-test split
    7. Persist scaler + encoder to models/
    """

    def __init__(self, csv_path: str = 'data/Crop_recommendation.csv'):
        self.csv_path = csv_path
        self.feature_cols = FEATURE_COLS
        self.le = LabelEncoder()
        self.scaler = StandardScaler()

    # ------------------------------------------------------------------
    def run(self) -> dict:
        """Execute the full pipeline and return a result dictionary."""
        df = self._load_and_validate()
        df = self._impute_missing(df)
        df = self._winsorize(df)
        df = self._encode_target(df)
        X_scaled, y = self._scale_features(df)
        splits = self._split(X_scaled, y)

        # Persist artefacts
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.scaler, 'models/scaler.pkl')
        joblib.dump(self.le,     'models/label_encoder.pkl')

        print(f"\n[Preprocessing] Scaler  -> models/scaler.pkl")
        print(f"[Preprocessing] Encoder -> models/label_encoder.pkl")

        return {
            'X_train':       splits[0],
            'X_test':        splits[1],
            'y_train':       splits[2],
            'y_test':        splits[3],
            'feature_names': self.feature_cols,
            'label_encoder': self.le,
            'scaler':        self.scaler,
            'df_original':   df,       # winsorized, unscaled DataFrame
        }

    # ------------------------------------------------------------------
    # Step 1 — Load & Validate
    # ------------------------------------------------------------------
    def _load_and_validate(self) -> pd.DataFrame:
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(
                f"Dataset not found at '{self.csv_path}'.\n"
                "Please download Crop_recommendation.csv from:\n"
                "  https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset\n"
                "and place it in the data/ folder."
            )
        df = pd.read_csv(self.csv_path)
        assert df.shape == (2200, 8), (
            f"Expected shape (2200, 8), got {df.shape}. "
            "Check the CSV file."
        )
        print("=" * 60)
        print("[Preprocessing] Dataset loaded successfully.")
        print(f"  Shape : {df.shape}")
        print(f"  Columns: {list(df.columns)}")
        print("\n[Preprocessing] Missing values per column:")
        print(df.isnull().sum().to_string())
        return df

    # ------------------------------------------------------------------
    # Step 2 — Missing Value Imputation
    # ------------------------------------------------------------------
    def _impute_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        for col in self.feature_cols:
            if df[col].isnull().any():
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                print(f"[Preprocessing] Imputed '{col}' with median={median_val:.4f}")
        return df

    # ------------------------------------------------------------------
    # Step 3 — Outlier Treatment via IQR Winsorization
    # ------------------------------------------------------------------
    def _winsorize(self, df: pd.DataFrame) -> pd.DataFrame:
        print("\n[Preprocessing] Applying IQR Winsorization …")
        for col in self.feature_cols:
            before_min = df[col].min()
            before_max = df[col].max()
            df[col] = winsorize_iqr(df[col])
            after_min = df[col].min()
            after_max = df[col].max()
            print(
                f"  {col:12s}  before=[{before_min:.2f}, {before_max:.2f}]"
                f"  after=[{after_min:.2f}, {after_max:.2f}]"
            )
        return df

    # ------------------------------------------------------------------
    # Step 4 — Target Label Encoding
    # ------------------------------------------------------------------
    def _encode_target(self, df: pd.DataFrame) -> pd.DataFrame:
        df['label_encoded'] = self.le.fit_transform(df['label'])
        label_map = dict(zip(self.le.classes_, self.le.transform(self.le.classes_)))
        print(f"\n[Preprocessing] Label encoding map ({len(label_map)} classes):")
        print("  " + str(label_map))
        return df

    # ------------------------------------------------------------------
    # Step 5 — Feature Scaling (StandardScaler — fit on training split)
    # ------------------------------------------------------------------
    def _scale_features(self, df: pd.DataFrame):
        X = df[self.feature_cols].values
        y = df['label_encoded'].values
        return X, y

    # ------------------------------------------------------------------
    # Step 6 — Stratified Train/Test Split + Fit Scaler on Train Only
    # ------------------------------------------------------------------
    def _split(self, X, y):
        X_train_raw, X_test_raw, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=42, stratify=y
        )
        # Fit scaler ONLY on training data
        X_train = self.scaler.fit_transform(X_train_raw)
        X_test  = self.scaler.transform(X_test_raw)

        assert X_train.shape[0] == 1760, f"Expected 1760 train rows, got {X_train.shape[0]}"
        assert X_test.shape[0]  == 440,  f"Expected 440 test rows, got {X_test.shape[0]}"

        print(f"\n[Preprocessing] Train set : {X_train.shape}")
        print(f"[Preprocessing] Test  set : {X_test.shape}")
        print("[Preprocessing] Split verified (1760 / 440)")
        return X_train, X_test, y_train, y_test
