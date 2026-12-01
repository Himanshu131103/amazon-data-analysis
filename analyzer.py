from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]


def clean_price(value):
    text = str(value).replace("₹", "").replace(",", "").strip()
    return float(text)


def load_and_clean_data(csv_path):
    df = pd.read_csv(csv_path)
    df = df.drop_duplicates(subset=["product_id"]).reset_index(drop=True)

    discounted_list = []
    actual_list = []
    discount_list = []
    category_list = []
    short_names = []

    for i in range(len(df)):
        discounted_list.append(clean_price(df.loc[i, "discounted_price"]))
        actual_list.append(clean_price(df.loc[i, "actual_price"]))

        disc = str(df.loc[i, "discount_percentage"]).replace("%", "").strip()
        discount_list.append(float(disc))

        main_cat = str(df.loc[i, "category"]).split("|")[0]
        main_cat = main_cat.replace("&", " & ")
        category_list.append(main_cat)

        name = str(df.loc[i, "product_name"])
        if len(name) > 35:
            short_names.append(name[:32] + "...")
        else:
            short_names.append(name)

    df["discounted_price"] = discounted_list
    df["actual_price"] = actual_list
    df["discount_percentage"] = discount_list
    df["main_category"] = category_list
    df["short_name"] = short_names

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["rating"] = df["rating"].fillna(df["rating"].median())

    df["rating_count"] = df["rating_count"].astype(str).str.replace(",", "", regex=False)
    df["rating_count"] = pd.to_numeric(df["rating_count"], errors="coerce")
    df["rating_count"] = df["rating_count"].fillna(df["rating_count"].median())

    df["est_revenue_cr"] = (df["discounted_price"] * df["rating_count"]) / 10000000
    return df


def get_key_insights(df):
    insights = []
    if df.empty:
        return ["No data available for selected filters."]

    cat_counts = df["main_category"].value_counts()
    insights.append(f"Top Category by Products: {cat_counts.index[0]} ({cat_counts.iloc[0]} products)")

    cat_rev = df.groupby("main_category")["est_revenue_cr"].sum()
    insights.append(f"Top Category by Est. Revenue: {cat_rev.idxmax()} (₹{cat_rev.max():,.1f} Cr)")

    best_row = df.loc[df["rating_count"].idxmax()]
    insights.append(f"Most Reviewed Product: {best_row['short_name']} ({int(best_row['rating_count']):,} reviews)")

    avg_save = (df["actual_price"] - df["discounted_price"]).mean()
    insights.append(f"Average Discount: {df['discount_percentage'].mean():.1f}% (Avg savings ₹{avg_save:,.0f})")

    return insights


def plot_categories(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    order = df["main_category"].value_counts().index
    sns.countplot(data=df, y="main_category", order=order, color="#FF9900", ax=ax)
    ax.set_title("Products per Category")
    ax.set_xlabel("Number of Products")
    ax.set_ylabel("Category")
    fig.tight_layout()
    return fig


def plot_category_revenue(df):
    cat_rev = df.groupby("main_category", as_index=False)["est_revenue_cr"].sum()
    cat_rev = cat_rev.sort_values("est_revenue_cr", ascending=False)

    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=cat_rev, x="est_revenue_cr", y="main_category", color="#232F3E", ax=ax)
    ax.set_title("Estimated Revenue by Category (₹ Crores)")
    ax.set_xlabel("Estimated Revenue (₹ Cr)")
    ax.set_ylabel("Category")
    fig.tight_layout()
    return fig


def plot_top_products(df):
    top_df = df.sort_values("est_revenue_cr", ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=top_df, x="est_revenue_cr", y="short_name", color="#146EB4", ax=ax)
    ax.set_title("Top 10 Products by Estimated Revenue (₹ Crores)")
    ax.set_xlabel("Estimated Revenue (₹ Cr)")
    ax.set_ylabel("Product")
    fig.tight_layout()
    return fig


def plot_ratings(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(df["rating"], bins=15, kde=True, color="#008296", ax=ax)
    ax.set_title("Customer Rating Distribution")
    ax.set_xlabel("Rating (1 to 5)")
    ax.set_ylabel("Count")
    fig.tight_layout()
    return fig


def plot_price_vs_rating(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.scatterplot(data=df, x="discounted_price", y="rating", color="#2E8B57", alpha=0.6, ax=ax)
    ax.set_title("Price (₹) vs Customer Rating")
    ax.set_xlabel("Discounted Price (₹)")
    ax.set_ylabel("Rating")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    base = Path(__file__).parent
    data = load_and_clean_data(base / "data" / "amazon.csv")
    print("Clean Rows:", len(data))
    for item in get_key_insights(data):
        print("-", item)

    charts_dir = base / "charts"
    charts_dir.mkdir(exist_ok=True)
    figs = {
        "01_categories.png": plot_categories(data),
        "02_category_revenue.png": plot_category_revenue(data),
        "03_top_products.png": plot_top_products(data),
        "04_ratings.png": plot_ratings(data),
        "05_price_vs_rating.png": plot_price_vs_rating(data),
    }
    for name, f in figs.items():
        f.savefig(charts_dir / name, dpi=150)
        plt.close(f)
    print("Saved 5 charts to", charts_dir)
