"""
src/gui.py
Smart Agriculture Decision Support System
Bahria University OEL | Artificial Intelligence

SmartAgriGUI: Tkinter-based tabbed GUI with four panels:
  Tab 1 — Crop Recommendation   (Decision Tree)
  Tab 2 — Soil Clustering       (KMeans)
  Tab 3 — Yield Prediction      (Linear Regression)
  Tab 4 — Visualizations        (scrollable PNG gallery)
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

import numpy as np
import joblib
import matplotlib
matplotlib.use('Agg')  # non-interactive backend for embedded plots
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from PIL import Image, ImageTk


# ─── colour / font constants ──────────────────────────────────────────────────
BG         = '#f0f4f0'
GREEN_DARK = '#2e7d32'
GREEN_MED  = '#388e3c'
GREEN_LITE = '#a5d6a7'
ACCENT     = '#1b5e20'
TEXT_DARK  = '#1a1a2e'
TEXT_MID   = '#3d3d5c'
WHITE      = '#ffffff'

FONT_TITLE  = ('Helvetica', 14, 'bold')
FONT_LABEL  = ('Helvetica', 11)
FONT_SMALL  = ('Helvetica', 9)
FONT_RESULT = ('Helvetica', 16, 'bold')


# ─── helpers ──────────────────────────────────────────────────────────────────
def embed_image(parent_frame, image_path: str,
                width: int = 600, height: int = 400) -> tk.Label:
    """Open a PNG, resize it, and pack it into parent_frame."""
    img   = Image.open(image_path).resize((width, height), Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    lbl   = tk.Label(parent_frame, image=photo, bg=BG)
    lbl.image = photo   # prevent garbage collection
    lbl.pack(pady=5)
    return lbl


def _load_models():
    """Lazily load all serialized artefacts from models/."""
    dt    = joblib.load('models/decision_tree.pkl')
    km    = joblib.load('models/kmeans.pkl')
    lr    = joblib.load('models/linear_regression.pkl')
    sc    = joblib.load('models/scaler.pkl')
    le    = joblib.load('models/label_encoder.pkl')
    return dt, km, lr, sc, le


FEATURE_LABELS = [
    ("Nitrogen (N)",          "kg/ha  [0 – 140]",      0.0,  140.0),
    ("Phosphorous (P)",       "kg/ha  [5 – 145]",      5.0,  145.0),
    ("Potassium (K)",         "kg/ha  [5 – 205]",      5.0,  205.0),
    ("Temperature",           "°C     [8.8 – 43.7]",   8.8,   43.7),
    ("Humidity",              "%      [14.3 – 99.98]", 14.3,  99.98),
    ("Soil pH",               "pH     [3.5 – 9.94]",   3.5,   9.94),
    ("Rainfall",              "mm     [20.2 – 298.6]", 20.2, 298.6),
]


class InputFrame(ttk.LabelFrame):
    """
    Reusable LabelFrame that renders 7 Entry widgets
    for the 7 agronomic features.
    """
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="  Soil & Climate Parameters  ",
                         padding=12, **kwargs)
        self._entries = []
        for i, (name, hint, lo, hi) in enumerate(FEATURE_LABELS):
            row_f = tk.Frame(self, bg=BG)
            row_f.grid(row=i, column=0, sticky='ew', pady=3)
            self.columnconfigure(0, weight=1)

            tk.Label(row_f, text=f"{name}:", font=FONT_LABEL,
                     bg=BG, fg=TEXT_DARK, width=22, anchor='w').pack(side='left')
            entry = ttk.Entry(row_f, font=FONT_LABEL, width=14)
            entry.pack(side='left', padx=(0, 8))
            tk.Label(row_f, text=hint, font=FONT_SMALL,
                     bg=BG, fg=TEXT_MID).pack(side='left')
            self._entries.append((entry, lo, hi))

    def get_values(self):
        """
        Read all 7 entries, validate ranges, and return a numpy array.
        Raises ValueError with a descriptive message on bad input.
        """
        names = [lbl for lbl, *_ in FEATURE_LABELS]
        values = []
        for (entry, lo, hi), name in zip(self._entries, names):
            raw = entry.get().strip()
            if not raw:
                raise ValueError(f"'{name}' is empty. Please enter a value.")
            try:
                val = float(raw)
            except ValueError:
                raise ValueError(f"'{name}' must be a number, got: '{raw}'")
            if not (lo <= val <= hi):
                raise ValueError(
                    f"'{name}' = {val} is outside the valid range [{lo}, {hi}]."
                )
            values.append(val)
        return np.array(values).reshape(1, -1)

    def clear(self):
        for entry, *_ in self._entries:
            entry.delete(0, tk.END)


# ══════════════════════════════════════════════════════════════════════════════
class SmartAgriGUI(tk.Tk):
    """Main application window with four tabbed panels."""

    def __init__(self):
        super().__init__()
        self.title("Smart Agriculture Decision Support System — Bahria University OEL")
        self.minsize(920, 680)
        self.configure(bg=BG)

        # ── global ttk style ──────────────────────────────────────────
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TNotebook',          background=BG)
        style.configure('TNotebook.Tab',      font=('Helvetica', 11, 'bold'),
                         padding=[14, 6], background='#c8e6c9')
        style.map('TNotebook.Tab',
                  background=[('selected', GREEN_DARK)],
                  foreground=[('selected', WHITE)])
        style.configure('TFrame',   background=BG)
        style.configure('TButton',
                         font=('Helvetica', 11, 'bold'),
                         foreground=WHITE,
                         background=GREEN_DARK,
                         padding=8)
        style.map('TButton',
                  background=[('active', ACCENT)])
        style.configure('TLabel',  font=FONT_LABEL, background=BG)
        style.configure('TEntry',  font=FONT_LABEL)
        style.configure('TLabelframe',       background=BG)
        style.configure('TLabelframe.Label', font=('Helvetica', 11, 'bold'),
                         foreground=GREEN_DARK, background=BG)

        # ── header banner ─────────────────────────────────────────────
        header = tk.Frame(self, bg=GREEN_DARK, height=60)
        header.pack(fill='x')
        tk.Label(
            header,
            text="🌾  Smart Agriculture Decision Support System",
            font=('Helvetica', 17, 'bold'),
            fg=WHITE, bg=GREEN_DARK
        ).pack(side='left', padx=20, pady=10)
        tk.Label(
            header,
            text="Bahria University OEL  |  AI",
            font=('Helvetica', 10),
            fg=GREEN_LITE, bg=GREEN_DARK
        ).pack(side='right', padx=20)

        # ── notebook ──────────────────────────────────────────────────
        nb = ttk.Notebook(self)
        nb.pack(fill='both', expand=True, padx=10, pady=10)

        tab1 = ttk.Frame(nb)
        tab2 = ttk.Frame(nb)
        tab3 = ttk.Frame(nb)
        tab4 = ttk.Frame(nb)

        nb.add(tab1, text='🌾  Crop Recommendation')
        nb.add(tab2, text='🗺  Soil Clustering')
        nb.add(tab3, text='📈  Yield Prediction')
        nb.add(tab4, text='📊  Visualizations')

        self._build_tab_crop(tab1)
        self._build_tab_cluster(tab2)
        self._build_tab_yield(tab3)
        self._build_tab_viz(tab4)

    # ══════════════════════════════════════════════════════════════════
    # TAB 1 — CROP RECOMMENDATION
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_crop(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        inner = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _resize(e):
            canvas.itemconfig(win_id, width=e.width)
        canvas.bind('<Configure>', _resize)

        def _update_scroll(e):
            canvas.configure(scrollregion=canvas.bbox('all'))
        inner.bind('<Configure>', _update_scroll)

        # Input frame
        inp = InputFrame(inner)
        inp.pack(fill='x', padx=20, pady=(15, 5))

        btn = ttk.Button(inner, text="🔍  Predict Crop",
                         command=lambda: self._predict_crop(inp, result_lbl, chart_frame))
        btn.pack(pady=8)

        result_lbl = tk.Label(
            inner, text="— enter values and click Predict —",
            font=FONT_RESULT, fg=GREEN_DARK, bg=BG, wraplength=800
        )
        result_lbl.pack(pady=4)

        chart_frame = tk.Frame(inner, bg=BG)
        chart_frame.pack(fill='both', expand=True, padx=20, pady=8)

    # ------------------------------------------------------------------
    def _predict_crop(self, inp: InputFrame, result_lbl: tk.Label, chart_frame: tk.Frame):
        try:
            X_raw = inp.get_values()
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        dt, km, lr, sc, le = _load_models()
        X_scaled = sc.transform(X_raw)
        pred_idx  = dt.predict(X_scaled)[0]
        pred_crop = le.inverse_transform([pred_idx])[0]
        proba     = dt.predict_proba(X_scaled)[0]

        # Top-3 predictions
        top3_idx  = np.argsort(proba)[::-1][:3]
        top3_crops = le.inverse_transform(top3_idx)
        top3_proba = proba[top3_idx]

        result_lbl.config(
            text=f"🌱  Recommended Crop:  {pred_crop.upper()}",
            fg=ACCENT
        )

        # Clear old chart
        for w in chart_frame.winfo_children():
            w.destroy()

        fig, ax = plt.subplots(figsize=(6, 2.5))
        colors  = ['#2e7d32', '#66bb6a', '#a5d6a7']
        ax.barh(top3_crops[::-1], top3_proba[::-1] * 100, color=colors[::-1])
        ax.set_xlabel('Confidence (%)', fontsize=9)
        ax.set_title('Top-3 Crop Predictions', fontsize=10, fontweight='bold')
        for i, (crop, p) in enumerate(zip(top3_crops[::-1], top3_proba[::-1])):
            ax.text(p * 100 + 0.5, i, f'{p*100:.1f}%', va='center', fontsize=8)
        ax.set_xlim(0, 110)
        fig.patch.set_facecolor(BG)
        ax.set_facecolor(BG)
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both')
        plt.close(fig)

    # ══════════════════════════════════════════════════════════════════
    # TAB 2 — SOIL CLUSTERING
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_cluster(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        inner  = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _resize(e): canvas.itemconfig(win_id, width=e.width)
        canvas.bind('<Configure>', _resize)
        def _update(e): canvas.configure(scrollregion=canvas.bbox('all'))
        inner.bind('<Configure>', _update)

        inp = InputFrame(inner)
        inp.pack(fill='x', padx=20, pady=(15, 5))

        cluster_lbl = tk.Label(
            inner, text="— enter values and click Assign Cluster —",
            font=FONT_RESULT, fg=GREEN_DARK, bg=BG, wraplength=800
        )

        interp_lbl = tk.Label(
            inner, text="", font=('Helvetica', 11),
            fg=TEXT_MID, bg=BG, wraplength=820, justify='left'
        )

        btn = ttk.Button(
            inner, text="🗺  Assign Cluster",
            command=lambda: self._assign_cluster(inp, cluster_lbl, interp_lbl)
        )
        btn.pack(pady=8)
        cluster_lbl.pack(pady=4)
        interp_lbl.pack(padx=20, pady=4)

        # Embedded cluster scatter plot
        scatter_lbl = tk.Label(inner, text="Cluster PCA Scatter Plot",
                               font=FONT_TITLE, fg=GREEN_DARK, bg=BG)
        scatter_lbl.pack(pady=(15, 2))
        if os.path.exists('results/cluster_scatter.png'):
            embed_image(inner, 'results/cluster_scatter.png', 700, 480)

    # ------------------------------------------------------------------
    def _assign_cluster(self, inp, cluster_lbl, interp_lbl):
        try:
            X_raw = inp.get_values()
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        dt, km, lr, sc, le = _load_models()
        X_scaled  = sc.transform(X_raw)
        cluster_id = int(km.predict(X_scaled)[0])

        # Load agronomic interpretation
        agro_text = self._get_cluster_label(km, sc, cluster_id)

        cluster_lbl.config(
            text=f"📍  Soil Profile assigned to  Cluster {cluster_id}",
            fg=ACCENT
        )
        interp_lbl.config(text=f"🌿  {agro_text}")

    # ------------------------------------------------------------------
    @staticmethod
    def _get_cluster_label(km_model, sc, cluster_id: int) -> str:
        """Generate an agronomic label for a given cluster center."""
        from src.models import _suggest_crops
        import pandas as pd
        from src.preprocessing import FEATURE_COLS

        centers_orig = sc.inverse_transform(km_model.cluster_centers_)
        row = dict(zip(FEATURE_COLS, centers_orig[cluster_id]))

        parts = []
        N   = row['N']
        P   = row['P']
        K   = row['K']
        T   = row['temperature']
        H   = row['humidity']
        ph  = row['ph']
        R   = row['rainfall']

        parts.append("Nitrogen-rich"    if N >= 80  else ("Nitrogen-poor"    if N <= 30   else "Moderate Nitrogen"))
        if P >= 80:  parts.append("High Phosphorous")
        if K >= 120: parts.append("High Potassium")
        elif K <= 40: parts.append("Low Potassium")
        parts.append("Hot climate"      if T >= 35  else ("Cool climate"      if T <= 15   else "Temperate climate"))
        if H >= 75:  parts.append("High humidity")
        elif H <= 45: parts.append("Low humidity")
        parts.append("Acidic soil"      if ph < 5.5 else ("Alkaline soil"     if ph > 7.5  else "Neutral pH"))
        parts.append("High rainfall"    if R >= 180 else ("Low rainfall"       if R <= 70   else "Moderate rainfall"))

        import pandas as pd
        row_series = pd.Series(row)
        hint = _suggest_crops(row_series)
        return ", ".join(parts) + ".\n" + hint

    # ══════════════════════════════════════════════════════════════════
    # TAB 3 — YIELD PREDICTION
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_yield(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        inner  = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _resize(e): canvas.itemconfig(win_id, width=e.width)
        canvas.bind('<Configure>', _resize)
        def _update(e): canvas.configure(scrollregion=canvas.bbox('all'))
        inner.bind('<Configure>', _update)

        inp = InputFrame(inner)
        inp.pack(fill='x', padx=20, pady=(15, 5))

        result_lbl = tk.Label(
            inner, text="— enter values and click Predict Yield —",
            font=FONT_RESULT, fg=GREEN_DARK, bg=BG
        )

        btn = ttk.Button(
            inner, text="📈  Predict Yield",
            command=lambda: self._predict_yield(inp, result_lbl)
        )
        btn.pack(pady=8)
        result_lbl.pack(pady=6)

        # Embedded actual vs predicted plot
        plot_lbl = tk.Label(inner, text="Actual vs Predicted Yield",
                            font=FONT_TITLE, fg=GREEN_DARK, bg=BG)
        plot_lbl.pack(pady=(15, 2))
        if os.path.exists('results/regression_actual_vs_predicted.png'):
            embed_image(inner, 'results/regression_actual_vs_predicted.png', 600, 500)

    # ------------------------------------------------------------------
    def _predict_yield(self, inp, result_lbl):
        try:
            X_raw = inp.get_values()
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        dt, km, lr, sc, le = _load_models()
        X_scaled = sc.transform(X_raw)
        yield_pred = float(lr.predict(X_scaled)[0])
        yield_pred = max(0.5, min(9.0, yield_pred))   # clip to realistic bounds

        result_lbl.config(
            text=f"🌾  Estimated Yield:  {yield_pred:.2f} t/ha",
            fg=ACCENT
        )

    # ══════════════════════════════════════════════════════════════════
    # TAB 4 — VISUALIZATIONS (scrollable PNG gallery)
    # ══════════════════════════════════════════════════════════════════
    def _build_tab_viz(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        inner  = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _resize(e): canvas.itemconfig(win_id, width=e.width)
        canvas.bind('<Configure>', _resize)
        def _update(e): canvas.configure(scrollregion=canvas.bbox('all'))
        inner.bind('<Configure>', _update)

        plots = [
            ("Feature Importance (Decision Tree)",
             'results/feature_importance.png'),
            ("Silhouette Scores vs K (KMeans)",
             'results/silhouette_scores.png'),
            ("Cluster Scatter — PCA 2D (KMeans)",
             'results/cluster_scatter.png'),
            ("Actual vs Predicted Yield (Linear Regression)",
             'results/regression_actual_vs_predicted.png'),
            ("Residual Analysis (Linear Regression)",
             'results/regression_residuals.png'),
            ("Confusion Matrix (Decision Tree)",
             'results/confusion_matrix.png'),
        ]

        for title, path in plots:
            tk.Label(
                inner, text=title,
                font=('Helvetica', 12, 'bold'),
                fg=GREEN_DARK, bg=BG
            ).pack(pady=(18, 4))

            if os.path.exists(path):
                embed_image(inner, path, 700, 460)
            else:
                tk.Label(
                    inner,
                    text=f"⚠  Plot not found: {path}\n"
                         "Run the training pipeline first (python main.py).",
                    font=FONT_SMALL, fg='red', bg=BG
                ).pack()

            sep = tk.Frame(inner, bg=GREEN_LITE, height=2)
            sep.pack(fill='x', padx=30, pady=6)
