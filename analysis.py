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

def main():
    try:
        df = load_metadata()
        print("\nBasic Info:")
        print(df.info())

        print("\nMissing values (selected columns):")
        print(df[["title","abstract","publish_time","authors","journal","source_x"]].isna().sum())

        df_clean = clean_prepare(df)

        # Basic statistics for numeric columns
        print("\nDescribe numeric columns:")
        print(df_clean.describe(include='number'))

        # Analyses
        years = compute_year_counts(df_clean)
        journals = top_journals(df_clean, n=10)
        sources = source_distribution(df_clean)
        words = top_title_words(df_clean, n=20)

        print("\nYear counts:\n", years)
        print("\nTop journals:\n", journals)
        print("\nSources:\n", sources)
        print("\nTop title words:\n", words)

        # Plots
        plot_year_counts(years)
        plot_top_journals(journals)
        plot_source_distribution(sources)
        plot_top_words_bar(words)

        print("\nFindings:")
        print("- Publications peak around pandemic years and vary by journal and source.")
        print("- Title word frequencies highlight common research themes.")
    except FileNotFoundError as e:
        print("Error:", e)
    except pd.errors.EmptyDataError:
        print("Error: The dataset file is empty or corrupted.")
    except Exception as e:
        print("Unexpected error:", e)

if __name__ == "__main__":
    main()
