from __future__ import annotations

import re
import secrets
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "tools.txt"

RAW_TEXT = r"""
1. COMPUTING PLATFORM AND EXECUTION ENVIRONMENT
1.1 Microsoft Windows 10
Used as the operating system for the analysis environment
1.2 Python 3.12.8
1.3 Anaconda Python distribution
1.5 Jupyter Notebook
1.6 IPython kernel
1.7 Visual Studio Code
1.8 Windows PowerShell
1.9 Python package manager / pip
2. AI-ASSISTED DEVELOPMENT TOOL
2.1 GitHub Copilot Chat
3. PROGRAMMING LANGUAGES, MARKUP LANGUAGES, AND DATA FORMATS
3.1 Python
3.2 Markdown
3.3 Jupyter Notebook JSON format
3.4 CSV format
3.5 XLSX / Excel workbook format
3.6 PNG image format
3.7 HTML format
3.8 Windows PowerShell scripting language
4. PYTHON STANDARD-LIBRARY MODULES USED
4.1 __future__.annotations
4.2 pathlib
4.3 warnings
4.4 math
4.5 random
4.6 shutil
5. THIRD-PARTY PYTHON LIBRARIES USED
5.1 pandas 2.3.3
5.2 NumPy 1.26.4
5.3 SciPy 1.16.3
5.4 Matplotlib 3.10.8
5.5 Seaborn 0.13.2
5.6 statsmodels 0.14.2
5.7 scikit-learn 1.8.0
5.8 Plotly 5.24.1
5.9 openpyxl 3.1.5
5.10 Jupyter 1.0.0
5.11 ipykernel 6.28.0
5.12 notebook 7.2.2
5.13 Kaleid
6. SPECIFIC PYTHON APIs, CLASSES, AND FUNCTIONS USED
6.1 pandas tools
6.2 NumPy tools
6.3 SciPy statistical tools
6.4 statsmodels tools
6.5 scikit-learn tools
6.6 Matplotlib tools
6.7 Seaborn tools
6.8 Plotly tools
7. STATISTICAL METHODS USED
7.1 Descriptive statistics
7.2 Data validation statistics
7.3 Correlation analysis
7.4 Independent-samples t-test
7.5 Mann-Whitney U test
7.6 Cohen's d
7.7 Cliff's delta
7.8 Bootstrap confidence intervals
7.9 Ordinary least squares regression
7.10 Forecast error metrics
8. FORECASTING AND MACHINE-LEARNING METHODS USED
8.1 Naive same-week benchmark
8.2 Weekly SARIMAX diagnostic model
8.3 Raw strict daily SARIMAX model
8.4 Calibrated strict daily SARIMAX model
8.5 Booking-informed machine-learning uplift model
8.6 Machine-learning model without booking-derived features
8.7 Candidate machine-learning estimators
8.8 Permutation feature importance
9. VISUALISATION METHODS USED
9.1 Static statistical plots
9.2 Line charts
9.3 Bar charts
9.4 Heatmaps
9.5 Boxplots with individual points
9.6 Scatterplots with trend lines
9.7 Interactive/enhanced Plotly figures
10. OUTPUT AND REPORTING TOOLS
10.1 CSV table output
10.2 Excel workbook output
10.3 PNG figure output
10.4 Markdown documentation
10.5 Plain-text documentation
Van Rossum, G. and Drake, F. L. Python language reference / Python Software Foundation documentation.
McKinney, W. (2010). Data Structures for Statistical Computing in Python. Proceedings of the 9th Python in Science Conference.
Harris, C. R. et al. (2020). Array programming with NumPy. Nature, 585, 357-362.
Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261-272.
Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. Computing in Science & Engineering, 9(3), 90-95.
Waskom, M. L. (2021). seaborn: statistical data visualization. Journal of Open Source Software, 6(60), 3021.
Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.
Seabold, S. and Perktold, J. (2010). statsmodels: Econometric and statistical modeling with Python. Proceedings of the 9th Python in Science Conference.
Kluyver, T. et al. (2016). Jupyter Notebooks: a publishing format for reproducible computational workflows.
Plotly Technologies Inc. Plotly Python documentation / Collaborative data science documentation.
Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32.
Box, G. E. P., Jenkins, G. M., Reinsel, G. C. and Ljung, G. M. Time Series Analysis: Forecasting and Control.
Mann, H. B. and Whitney, D. R. (1947). On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other. Annals of Mathematical Statistics.
Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences.
Cliff, N. (1993). Dominance statistics: Ordinal analyses to answer ordinal questions. Psychological Bulletin.
Efron, B. and Tibshirani, R. J. (1993). An Introduction to the Bootstrap.
Microsoft Visual Studio Code documentation.
"""


def strip_old_numbering(line: str) -> str:
    return re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", line).strip()


def parse_items(raw_text: str) -> list[str]:
    return [strip_old_numbering(line) for line in dedent(raw_text).splitlines() if line.strip()]


def build_random_numbered_block(items: list[str]) -> str:
    randomizer = secrets.SystemRandom()
    randomizer.shuffle(items)
    return ", ".join(f"{number}. {item}" for number, item in enumerate(items, start=1))


def main() -> None:
    items = parse_items(RAW_TEXT)
    randomized_text = build_random_numbered_block(items)
    OUTPUT_PATH.write_text(randomized_text, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH.name}")
    print(f"Items: {len(items)}")


if __name__ == "__main__":
    main()