# Frameworks_Assignment — CORD-19 Metadata Exploration & Streamlit App

This project guides you through loading, cleaning, analyzing, and visualizing the **CORD-19** `metadata.csv` file,
and includes a simple **Streamlit** app to interact with the data.

## 📦 Contents
- `notebooks/cord19_analysis.ipynb` — Jupyter notebook (exploration, cleaning, analysis, visuals)
- `scripts/analysis.py` — Python script with the same analysis and saved plots
- `app.py` — Streamlit app for interactive exploration
- `data/sample_metadata.csv` — Tiny sample so everything runs without the full dataset
- `requirements.txt` — Dependencies

## ✅ Requirements
- Python 3.9+
- pandas
- matplotlib
- streamlit

Install packages:
```bash
pip install -r requirements.txt
```

## 📥 Data
Download `metadata.csv` from the CORD-19 dataset (Kaggle) and place it into the `data/` folder.
If not present, the code will fall back to `data/sample_metadata.csv` for demos.

Kaggle dataset: https://www.kaggle.com/allen-institute-for-ai/CORD-19-research-challenge

## ▶️ Run the Analysis (Script)
```bash
python scripts/analysis.py
```
Plots are saved under `outputs/` and displayed on screen.

## 🌐 Run the Streamlit App
```bash
streamlit run app.py
```
Then open the provided local URL in your browser.

## 🧪 What the Analysis Includes
- Load and explore data (shape, info, missing values)
- Clean: parse publish dates, extract `year`, compute `abstract_word_count`
- Basic stats for numeric columns
- Groupings: publications by year, top journals, source distribution
- Simple word frequency for paper titles
- Visuals (Matplotlib only): bar charts for year, journals, sources; top title words

## 📝 Notes & Tips
- Start with `sample_metadata.csv` if the full file is too large.
- Ensure `metadata.csv` has at least the columns used here: `title`, `abstract`, `publish_time`, `authors`, `journal`, `source_x`.
- The word frequency is simple and stopword-based—sufficient for beginners.

## 🧭 Submission
Create a GitHub repo named **Frameworks_Assignment**, upload these files/folders, and submit the repo URL.
