from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

from analyzer import (
    get_key_insights,
    load_and_clean_data,
    plot_categories,
    plot_category_revenue,
    plot_price_vs_rating,
    plot_ratings,
    plot_top_products,
)

st.set_page_config(page_title="Amazon Data Analysis", layout="wide")

st.title("Amazon India Data Analysis Dashboard")

data_path = Path(__file__).parent / "data" / "amazon.csv"
df = load_and_clean_data(data_path)

categories = sorted(df["main_category"].unique().tolist())
selected_cats = st.sidebar.multiselect("Select Category", categories, default=categories)
min_rating = st.sidebar.slider("Minimum Rating", 0.0, 5.0, 0.0, 0.1)

filtered = df[df["main_category"].isin(selected_cats)]
filtered = filtered[filtered["rating"] >= min_rating]

if filtered.empty:
    st.warning("No products match your filters.")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Products", len(filtered))
col2.metric("Est. Revenue", f"₹{filtered['est_revenue_cr'].sum():,.1f} Cr")
col3.metric("Avg Price", f"₹{filtered['discounted_price'].mean():,.0f}")
col4.metric("Avg Rating", f"{filtered['rating'].mean():.2f} / 5.0")

st.subheader("Key Insights")
for text in get_key_insights(filtered):
    st.info(text)

c1, c2 = st.columns(2)
with c1:
    fig1 = plot_categories(filtered)
    st.pyplot(fig1)
    plt.close(fig1)

with c2:
    fig2 = plot_category_revenue(filtered)
    st.pyplot(fig2)
    plt.close(fig2)

c3, c4 = st.columns(2)
with c3:
    fig3 = plot_top_products(filtered)
    st.pyplot(fig3)
    plt.close(fig3)

with c4:
    fig4 = plot_ratings(filtered)
    st.pyplot(fig4)
    plt.close(fig4)

fig5 = plot_price_vs_rating(filtered)
st.pyplot(fig5)
plt.close(fig5)

st.subheader("Dataset Preview")
cols = ["short_name", "main_category", "discounted_price", "actual_price", "discount_percentage", "rating", "rating_count"]
st.dataframe(filtered[cols].head(50), hide_index=True)
