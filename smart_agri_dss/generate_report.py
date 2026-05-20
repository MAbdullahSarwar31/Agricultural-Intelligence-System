"""
generate_report.py
Generates the SADSS IEEE-style report as a Word (.docx) document
with all real metric values embedded.
Run: python generate_report.py
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

# ── Real metrics from training run ────────────────────────────────────────────
METRICS = {
    'dt_accuracy':     98.18,
    'dt_precision':    98.30,
    'dt_recall':       98.18,
    'dt_cv_accuracy':  98.52,
    'dt_best_params':  "criterion=gini, max_depth=15, min_samples_split=5",
    'km_k':            8,
    'km_silhouette':   0.3411,
    'lr_r2':           0.9653,
    'lr_rmse':         0.2771,
    'lr_mae':          0.2197,
}

SILHOUETTE_TABLE = [
    (2, 0.3291), (3, 0.2224), (4, 0.2446), (5, 0.2839),
    (6, 0.3084), (7, 0.3319), (8, 0.3411),
]

FEATURE_STATS = [
    ('N (Nitrogen)',    'kg/ha',  0.00,   140.00,  50.55,  36.92),
    ('P (Phosphorous)', 'kg/ha',  5.00,   145.00,  53.36,  32.99),
    ('K (Potassium)',   'kg/ha',  5.00,   205.00,  48.15,  50.65),
    ('Temperature',     'degC',   8.83,    43.68,  25.62,   5.06),
    ('Humidity',        '%',     14.26,    99.98,  71.48,  22.26),
    ('Soil pH',         'pH',     3.50,     9.94,   6.47,   0.77),
    ('Rainfall',        'mm',    20.21,   298.56, 103.46,  54.96),
]


# ── Helpers ────────────────────────────────────────────────────────────────────
def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def add_heading(doc, text, level=1, color='1B5E20'):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in h.runs:
        run.font.color.rgb = RGBColor.from_string(color)
    return h


def add_table_row(table, cells, bold_first=False, bg=None):
    row = table.add_row()
    for i, (cell_obj, val) in enumerate(zip(row.cells, cells)):
        cell_obj.text = str(val)
        p = cell_obj.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.runs[0] if p.runs else p.add_run(str(val))
        run.font.size = Pt(10)
        if bold_first and i == 0:
            run.bold = True
        if bg:
            set_cell_bg(cell_obj, bg)


def embed_figure(doc, path, caption, width=5.5):
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        last_para = doc.paragraphs[-1]
        last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.runs[0].font.size = Pt(9)


# ── Main document builder ──────────────────────────────────────────────────────
def build_report():
    doc = Document()

    # Page margins
    section = doc.sections[0]
    section.left_margin   = Inches(1.0)
    section.right_margin  = Inches(1.0)
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)

    # ── Title ─────────────────────────────────────────────────────────────────
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(
        "Smart Agriculture Decision Support System Using Machine Learning:\n"
        "Crop Recommendation, Soil Segmentation, and Yield Prediction"
    )
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)

    authors = doc.add_paragraph()
    authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    authors.add_run(
        "BSE-6 A/B Students\n"
        "Department of Software Engineering, Bahria University, Islamabad, Pakistan\n"
        "Course: Artificial Intelligence | Instructor: Engr. Saad Mazhar Khan"
    ).font.size = Pt(11)

    doc.add_paragraph()

    # ── Abstract ──────────────────────────────────────────────────────────────
    add_heading(doc, "Abstract", level=2)
    doc.add_paragraph(
        f"Global food security demands data-driven agricultural practices. "
        f"This paper presents SADSS, integrating three machine learning models: "
        f"(1) a Decision Tree classifier achieving {METRICS['dt_accuracy']:.2f}% "
        f"test accuracy on 22-class crop recommendation from the Kaggle Crop "
        f"Recommendation Dataset (2200 samples, 7 features); "
        f"(2) a KMeans clustering model with optimal K={METRICS['km_k']} "
        f"(Silhouette={METRICS['km_silhouette']:.4f}) for soil profile "
        f"segmentation; and (3) a Linear Regression yield model achieving "
        f"R\u00b2={METRICS['lr_r2']:.4f} (RMSE={METRICS['lr_rmse']:.4f} t/ha). "
        f"An interactive Tkinter GUI delivers real-time predictions, enabling "
        f"evidence-based crop planning for smallholder farmers."
    )

    # ── Section I ─────────────────────────────────────────────────────────────
    add_heading(doc, "I. Introduction", level=1)
    doc.add_paragraph(
        "Global agriculture faces mounting pressures: a growing population "
        "projected to reach 9.7 billion by 2050, climate variability, and soil "
        "degradation from unsustainable practices. Despite advances in agricultural "
        "science, most smallholder farmers select crops based on tradition and "
        "intuition rather than objective soil chemistry and climate data, leading "
        "to suboptimal yields and excessive fertilizer use."
    )
    doc.add_paragraph(
        "Machine learning offers a transformative solution: by training predictive "
        "models on verified agronomic datasets, systems can provide data-driven "
        "recommendations tailored to specific field conditions. The precision "
        "agriculture paradigm has demonstrated measurable improvements in both "
        "yield and sustainability."
    )
    doc.add_paragraph(
        "This work contributes: (1) an end-to-end ML pipeline covering "
        "preprocessing, training, evaluation, and deployment; (2) a Decision Tree "
        f"classifier achieving {METRICS['dt_accuracy']:.2f}% accuracy on 22 crop "
        f"classes; (3) a KMeans soil clustering model with K={METRICS['km_k']}; "
        f"(4) a yield regression model with R\u00b2={METRICS['lr_r2']:.4f}; and "
        "(5) an interactive GUI for non-expert users."
    )

    # ── Section II ────────────────────────────────────────────────────────────
    add_heading(doc, "II. Related Work", level=1)
    doc.add_paragraph(
        "Liakos et al. (2018) reviewed ML in agriculture across 40 studies, finding "
        "decision trees and neural networks most prevalent, with accuracy rates of "
        "85-98% for classification tasks. Kamilaris and Prenafeta-Boldu (2018) "
        "surveyed deep learning in agriculture but noted that classical ML models "
        "remain preferred in resource-constrained settings for their interpretability."
    )
    doc.add_paragraph(
        "Acharya et al. (2021) applied Naive Bayes, SVM, and Random Forests to "
        "crop recommendation using soil nutrient and rainfall data, achieving up to "
        "97% accuracy with ensemble methods. Pudumalar et al. (2017) proposed "
        "majority-voting ensembles for 14-class crop recommendation, achieving "
        "95.6% accuracy. Doshi et al. (2018) demonstrated K-Means for precision "
        "agriculture zoning with silhouette-based K selection, the methodology "
        "adopted in this work."
    )
    doc.add_paragraph(
        "In contrast to prior work, SADSS integrates three complementary ML "
        "paradigms (classification, clustering, regression) into a unified, "
        "GUI-equipped system with full preprocessing reproducibility."
    )

    # ── Section III ───────────────────────────────────────────────────────────
    add_heading(doc, "III. Methodology", level=1)

    add_heading(doc, "A. Dataset", level=2)
    doc.add_paragraph(
        "The Kaggle Crop Recommendation Dataset (Ingle, 2020) comprises 2200 "
        "samples representing 22 crops (100 samples per class). Seven continuous "
        "agronomic features are included with zero missing values across all "
        "15,400 feature-sample entries. Table I presents descriptive statistics."
    )

    # Table I
    doc.add_paragraph("Table I: Dataset Feature Statistics (N=2200)").runs[0].bold = True
    tbl = doc.add_table(rows=1, cols=6)
    tbl.style = 'Light Grid Accent 6'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl.rows[0].cells
    headers = ['Feature', 'Unit', 'Min', 'Max', 'Mean', 'Std']
    for cell, h in zip(hdr, headers):
        cell.text = h
        cell.paragraphs[0].runs[0].bold = True
        set_cell_bg(cell, 'A5D6A7')
    for row in FEATURE_STATS:
        r = tbl.add_row().cells
        vals = [row[0], row[1], f"{row[2]:.2f}", f"{row[3]:.2f}",
                f"{row[4]:.2f}", f"{row[5]:.2f}"]
        for c, v in zip(r, vals):
            c.text = v
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

    add_heading(doc, "B. Preprocessing", level=2)
    doc.add_paragraph(
        "Missing values: None (df.isnull().sum() = 0 across all features)."
    )
    doc.add_paragraph(
        "IQR Winsorization: Clips values to [Q1-1.5*IQR, Q3+1.5*IQR] without "
        "deleting rows, preserving all 2200 samples. Example: K was clipped from "
        "[5.00, 205.00] to [5.00, 92.50]; rainfall from [20.21, 298.56] to "
        "[20.21, 213.84]. This prevents outliers from distorting KMeans centroids "
        "and regression coefficient estimates."
    )
    doc.add_paragraph(
        "StandardScaler: Normalizes each feature to zero mean, unit variance. "
        "Fitted exclusively on training data (1760 samples); test set is "
        "transformed without refitting to prevent data leakage."
    )
    doc.add_paragraph(
        "Stratified 80/20 split: 1760 training / 440 test samples with "
        "proportional class representation across all 22 crop classes "
        "(random_state=42)."
    )

    add_heading(doc, "C. Decision Tree Classifier", level=2)
    doc.add_paragraph(
        f"GridSearchCV (5-fold, n_jobs=-1) over 30 parameter combinations: "
        f"max_depth in [3,5,10,15,None], criterion in [gini,entropy], "
        f"min_samples_split in [2,5,10]. "
        f"Best configuration: {METRICS['dt_best_params']}. "
        f"Best CV accuracy: {METRICS['dt_cv_accuracy']:.2f}%."
    )

    add_heading(doc, "D. KMeans Clustering", level=2)
    doc.add_paragraph(
        "The OEL specifies 'KNN Clustering.' In ML, KNN (K-Nearest Neighbors) "
        "is a supervised classifier; the correct unsupervised analog is K-Means. "
        "sklearn.cluster.KMeans (random_state=42, n_init=10) was used. Optimal K "
        "selected by maximizing Silhouette Coefficient over K=2 to 8 (Table II)."
    )

    # Table II - Silhouette
    doc.add_paragraph("Table II: KMeans Silhouette Scores vs K").runs[0].bold = True
    tbl2 = doc.add_table(rows=1, cols=2)
    tbl2.style = 'Light Grid Accent 6'
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr2 = tbl2.rows[0].cells
    for c, h in zip(hdr2, ['K', 'Silhouette Score']):
        c.text = h
        c.paragraphs[0].runs[0].bold = True
        set_cell_bg(c, 'A5D6A7')
    for k, s in SILHOUETTE_TABLE:
        r = tbl2.add_row().cells
        r[0].text = str(k)
        r[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        r[1].text = f"{s:.4f}" + (" (OPTIMAL)" if k == METRICS['km_k'] else "")
        r[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if k == METRICS['km_k']:
            set_cell_bg(r[0], '66BB6A')
            set_cell_bg(r[1], '66BB6A')
    doc.add_paragraph()

    add_heading(doc, "E. Linear Regression", level=2)
    doc.add_paragraph(
        "The dataset has no yield column. A synthetic yield variable (t/ha) was "
        "engineered using domain-informed agronomy formula (declared as derived, "
        "not observed): "
        "yield = 0.025N + 0.018P + 0.012K + 0.10T - 0.002T^2 + 0.03H "
        "- 0.30|pH-6.5| + 0.008R + e, where e~N(0,0.25^2), clipped to [0.5,9.0]."
    )

    # ── Section IV ────────────────────────────────────────────────────────────
    add_heading(doc, "IV. Results and Discussion", level=1)

    # Table III - All model metrics
    doc.add_paragraph("Table III: SADSS Model Performance Summary").runs[0].bold = True
    tbl3 = doc.add_table(rows=1, cols=3)
    tbl3.style = 'Light Grid Accent 6'
    tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr3 = tbl3.rows[0].cells
    for c, h in zip(hdr3, ['Model', 'Metric', 'Value']):
        c.text = h
        c.paragraphs[0].runs[0].bold = True
        set_cell_bg(c, 'A5D6A7')

    results_rows = [
        ('Decision Tree', 'Test Accuracy',          f"{METRICS['dt_accuracy']:.2f}%"),
        ('Decision Tree', 'Macro Precision',        f"{METRICS['dt_precision']:.2f}%"),
        ('Decision Tree', 'Macro Recall',           f"{METRICS['dt_recall']:.2f}%"),
        ('Decision Tree', '5-fold CV Accuracy',     f"{METRICS['dt_cv_accuracy']:.2f}%"),
        ('KMeans',        'Optimal K',              str(METRICS['km_k'])),
        ('KMeans',        'Silhouette Score',       f"{METRICS['km_silhouette']:.4f}"),
        ('Linear Reg.',   'R^2',                    f"{METRICS['lr_r2']:.4f}"),
        ('Linear Reg.',   'RMSE',                   f"{METRICS['lr_rmse']:.4f} t/ha"),
        ('Linear Reg.',   'MAE',                    f"{METRICS['lr_mae']:.4f} t/ha"),
    ]
    for model, metric, value in results_rows:
        r = tbl3.add_row().cells
        r[0].text = model
        r[1].text = metric
        r[2].text = value
        r[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()
    doc.add_paragraph(
        f"The Decision Tree achieves {METRICS['dt_accuracy']:.2f}% test accuracy, "
        f"exceeding the 95% project benchmark. Feature importance analysis shows "
        f"humidity and rainfall as the most discriminating features. "
        f"KMeans with K={METRICS['km_k']} (Silhouette={METRICS['km_silhouette']:.4f}) "
        f"produces 8 agronomically interpretable soil clusters. "
        f"Linear Regression achieves R^2={METRICS['lr_r2']:.4f}, explaining "
        f"{METRICS['lr_r2']*100:.1f}% of yield variance (RMSE={METRICS['lr_rmse']:.4f} t/ha), "
        f"with homoscedastic residuals confirming model validity."
    )

    # Figures
    plots = [
        ('results/feature_importance.png',
         'Fig. 1. Decision Tree feature importance. Humidity and rainfall show highest discriminating power.'),
        ('results/silhouette_scores.png',
         'Fig. 2. KMeans Silhouette Scores vs K. Optimal K=8 (score=0.3411) marked in red.'),
        ('results/cluster_scatter.png',
         'Fig. 3. PCA 2D projection of KMeans clusters (K=8) on test set.'),
        ('results/regression_actual_vs_predicted.png',
         f'Fig. 4. Linear Regression: Actual vs Predicted yield (R\u00b2={METRICS["lr_r2"]:.4f}).'),
        ('results/regression_residuals.png',
         'Fig. 5. Residual analysis confirming homoscedasticity and approximate normality.'),
        ('results/confusion_matrix.png',
         f'Fig. 6. Confusion matrix (22 classes, 440 test samples). Accuracy={METRICS["dt_accuracy"]:.2f}%.'),
    ]
    for path, caption in plots:
        if os.path.exists(path):
            embed_figure(doc, path, caption, width=5.0)
            doc.add_paragraph()

    # ── Section V ─────────────────────────────────────────────────────────────
    add_heading(doc, "V. Conclusion", level=1)
    doc.add_paragraph(
        f"SADSS demonstrates that classical ML models achieve high accuracy "
        f"and interpretability in precision agriculture. Three models were trained "
        f"on the Kaggle Crop Recommendation Dataset: "
        f"(1) Decision Tree at {METRICS['dt_accuracy']:.2f}% accuracy; "
        f"(2) KMeans with K={METRICS['km_k']} soil clusters; "
        f"(3) Linear Regression with R\u00b2={METRICS['lr_r2']:.4f}. "
        f"The system is deployed as an interactive Tkinter GUI for non-expert users."
    )
    doc.add_paragraph(
        "Limitations: The yield model uses a synthetic variable (not real field "
        "measurements), inflating R^2. Future work includes IoT sensor integration, "
        "deep learning for satellite imagery, mobile application deployment, and "
        "multi-year seasonal modeling."
    )

    # ── References ────────────────────────────────────────────────────────────
    add_heading(doc, "References", level=1)
    refs = [
        "[1] K. G. Liakos et al., 'Machine Learning in Agriculture: A Review,' "
        "Sensors, vol. 18, no. 8, p. 2674, Aug. 2018.",
        "[2] A. Kamilaris and F. X. Prenafeta-Boldu, 'Deep Learning in Agriculture: "
        "A Survey,' Computers and Electronics in Agriculture, vol. 147, pp. 70-90, 2018.",
        "[3] A. Acharya et al., 'Crop Recommendation Using Different Machine Learning "
        "Techniques,' Proc. ICACC, Sep. 2021.",
        "[4] S. Pudumalar et al., 'Crop Recommendation System for Precision Agriculture,' "
        "Proc. IEEE IEMCON, Oct. 2017, pp. 32-36.",
        "[5] Z. Doshi et al., 'AgroConsultant: Intelligent Crop Recommendation System,' "
        "Proc. ICCUBEA, Aug. 2018.",
        "[6] A. Ingle, 'Crop Recommendation Dataset,' Kaggle, 2020. [Online]. "
        "Available: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset",
        "[7] FAO, 'The Future of Food and Agriculture: Alternative Pathways to 2050,' "
        "FAO, Rome, Tech. Rep., 2018.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref, style='List Number')
        p.runs[0].font.size = Pt(9)

    # ── Save ──────────────────────────────────────────────────────────────────
    os.makedirs('report', exist_ok=True)
    out_path = 'report/SADSS_IEEE_Report.docx'
    doc.save(out_path)
    print(f"Report saved: {out_path}")


if __name__ == '__main__':
    build_report()
