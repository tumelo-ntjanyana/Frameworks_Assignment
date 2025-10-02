import pandas as pd
import matplotlib.pyplot as plt
import re
from collections import Counter
from pathlib import Path

# ----- Config -----
DATA_DIR = Path("data")
DEFAULT_CSV = DATA_DIR / "metadata.csv"         # expected real file name
SAMPLE_CSV  = DATA_DIR / "sample_metadata.csv"  # fallback for demos
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ----- Loading -----
def load_metadata():
    # Try the real metadata.csv first; fall back to sample if missing
    if DEFAULT_CSV.exists():
        df = pd.read_csv(DEFAULT_CSV, low_memory=False)
        used = DEFAULT_CSV
    elif SAMPLE_CSV.exists():
        df = pd.read_csv(SAMPLE_CSV, low_memory=False)
        used = SAMPLE_CSV
    else:
        raise FileNotFoundError("Neither metadata.csv nor sample_metadata.csv found in ./data")
    print(f"Loaded: {used} | shape={df.shape}")
    return df

# ----- Cleaning & Preparation -----
def clean_prepare(df: pd.DataFrame):
    # Ensure expected columns exist
    for col in ["title", "abstract", "publish_time", "authors", "journal", "source_x"]:
        if col not in df.columns:
            df[col] = pd.NA

    # Convert publish_time to datetime and extract year
    df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
    df["year"] = df["publish_time"].dt.year

    # Example derived feature: abstract word count
    df["abstract_word_count"] = df["abstract"].fillna("").apply(lambda s: len(str(s).split()))

    # Drop rows with missing year for time-based analysis
    df_clean = df.dropna(subset=["year"]).copy()
    df_clean["year"] = df_clean["year"].astype(int)
    return df_clean

# ----- Basic Analysis -----
def compute_year_counts(df: pd.DataFrame):
    return df["year"].value_counts().sort_index()

def top_journals(df: pd.DataFrame, n=10):
    return df["journal"].fillna("Unknown").value_counts().head(n)

def source_distribution(df: pd.DataFrame):
    return df["source_x"].fillna("Unknown").value_counts()

STOPWORDS = set("""a an and are as at be by for from has have in is it its of on or that the to was were with 
                  we our they their this those these you your i he she them his her not no yes study research covid 
                  covid-19 sars-cov-2 covid19 effect effects data results analysis review trial trials""".split())

def top_title_words(df: pd.DataFrame, n=20):
    titles = df["title"].dropna().astype(str).str.lower()
    tokens = []
    for t in titles:
        # keep words only
        words = re.findall(r"[a-zA-Z0-9\-]+", t)
        words = [w for w in words if len(w) > 2 and w not in STOPWORDS]
        tokens.extend(words)
    counts = Counter(tokens)
    return counts.most_common(n)

# ----- Visualizations (Matplotlib only, one chart per figure) -----
def plot_year_counts(year_counts: pd.Series):
    plt.figure(figsize=(8,5))
    plt.bar(year_counts.index, year_counts.values)
    plt.title("Publications by Year")
    plt.xlabel("Year")
    plt.ylabel("Paper Count")
    plt.tight_layout()
    out = OUTPUT_DIR / "publications_by_year.png"
    plt.savefig(out, dpi=150)
    plt.show()
    print(f"Saved: {out}")

def plot_top_journals(journal_counts: pd.Series):
    plt.figure(figsize=(10,6))
    journal_counts.plot(kind="bar")
    plt.title("Top Publishing Journals")
    plt.xlabel("Journal")
    plt.ylabel("Paper Count")
    plt.tight_layout()
    out = OUTPUT_DIR / "top_journals.png"
    plt.savefig(out, dpi=150)
    plt.show()
    print(f"Saved: {out}")

def plot_source_distribution(src_counts: pd.Series):
    plt.figure(figsize=(8,5))
    src_counts.plot(kind="bar")
    plt.title("Distribution by Source")
    plt.xlabel("Source")
    plt.ylabel("Paper Count")
    plt.tight_layout()
    out = OUTPUT_DIR / "source_distribution.png"
    plt.savefig(out, dpi=150)
    plt.show()
    print(f"Saved: {out}")

def plot_top_words_bar(top_words):
    words, counts = zip(*top_words) if top_words else ([], [])
    plt.figure(figsize=(10,6))
    plt.bar(range(len(words)), counts)
    plt.xticks(range(len(words)), words, rotation=45, ha="right")
    plt.title("Top Words in Paper Titles")
    plt.xlabel("Word")
    plt.ylabel("Frequency")
    plt.tight_layout()
    out = OUTPUT_DIR / "top_title_words.png"
    plt.savefig(out, dpi=150)
    plt.show()
    print(f"Saved: {out}")

import streamlit as st

st.set_page_config(page_title="CORD-19 Data Explorer", layout="wide")
st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers (metadata.csv). "
         "Place the **metadata.csv** file into the `data/` folder, or use the provided sample.")

# Load & clean
try:
    df = load_metadata()
    df_clean = clean_prepare(df)
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar controls
st.sidebar.header("Filters")
min_year, max_year = int(df_clean["year"].min()), int(df_clean["year"].max())
year_range = st.sidebar.slider("Year range", min_year, max_year, (min_year, max_year))
sel_journals = st.sidebar.multiselect("Select journals", options=sorted(df_clean["journal"].dropna().unique().tolist())[:50])

# Apply filters
filtered = df_clean[(df_clean["year"] >= year_range[0]) & (df_clean["year"] <= year_range[1])]
if sel_journals:
    filtered = filtered[filtered["journal"].isin(sel_journals)]

st.subheader("Sample of Data")
st.dataframe(filtered.head(50))

# Recompute metrics on filtered data
years = compute_year_counts(filtered)
journals = top_journals(filtered, n=10)
sources = source_distribution(filtered)
words = top_title_words(filtered, n=20)

# Charts
st.subheader("Publications by Year")
fig1 = plt.figure(figsize=(8,5))
plt.bar(years.index, years.values)
plt.title("Publications by Year")
plt.xlabel("Year")
plt.ylabel("Paper Count")
plt.tight_layout()
st.pyplot(fig1)

st.subheader("Top Publishing Journals")
fig2 = plt.figure(figsize=(10,6))
journals.plot(kind="bar")
plt.title("Top Publishing Journals")
plt.xlabel("Journal")
plt.ylabel("Paper Count")
plt.tight_layout()
st.pyplot(fig2)

st.subheader("Distribution by Source")
fig3 = plt.figure(figsize=(8,5))
sources.plot(kind="bar")
plt.title("Distribution by Source")
plt.xlabel("Source")
plt.ylabel("Paper Count")
plt.tight_layout()
st.pyplot(fig3)

st.subheader("Top Words in Titles")
fig4 = plt.figure(figsize=(10,6))
if words:
    w,c = zip(*words)
    plt.bar(range(len(w)), c)
    plt.xticks(range(len(w)), w, rotation=45, ha="right")
plt.title("Top Words in Paper Titles")
plt.xlabel("Word")
plt.ylabel("Frequency")
plt.tight_layout()
st.pyplot(fig4)

st.info("Tip: For the full dataset, download `metadata.csv` from the Kaggle CORD-19 dataset and place it into the `data/` folder.")
