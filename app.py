import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(
    page_title="Zomato Data Dashboard",
    layout="wide"
)

# -------------------------------
# Load Data
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("Zomato data .csv")

    # Clean rating
    df["rate"] = df["rate"].apply(lambda x: float(str(x).split('/')[0]))
    return df

df = load_data()

# -------------------------------
# Sidebar Filters
# -------------------------------
st.sidebar.title("Filters")

restaurant_type = st.sidebar.multiselect(
    "Select Restaurant Type",
    df["listed_in(type)"].unique(),
    default=df["listed_in(type)"].unique()
)

online_order = st.sidebar.selectbox(
    "Online Order",
    ["All", "Yes", "No"]
)

# Apply filters
filtered_df = df[df["listed_in(type)"].isin(restaurant_type)]

if online_order != "All":
    filtered_df = filtered_df[filtered_df["online_order"] == online_order]

# -------------------------------
# Title
# -------------------------------
st.title("🍽️ Zomato Restaurant Analytics Dashboard")

# -------------------------------
# Metrics
# -------------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Total Restaurants", len(filtered_df))
col2.metric("Avg Rating", round(filtered_df["rate"].mean(), 2))
col3.metric("Avg Cost (for two)", int(filtered_df["approx_cost(for two people)"].mean()))

# -------------------------------
# Charts
# -------------------------------

# 1. Restaurant Type Count
st.subheader("Restaurant Type Distribution")
fig1, ax1 = plt.subplots()
filtered_df["listed_in(type)"].value_counts().plot(kind="bar", ax=ax1)
st.pyplot(fig1)

# 2. Votes by Type
st.subheader("Votes by Restaurant Type")
votes = filtered_df.groupby("listed_in(type)")["votes"].sum()

fig2, ax2 = plt.subplots()
votes.plot(marker="o", ax=ax2)
st.pyplot(fig2)

# 3. Rating Distribution
st.subheader("Rating Distribution")
fig3, ax3 = plt.subplots()
ax3.hist(filtered_df["rate"], bins=20)
st.pyplot(fig3)

# 4. Cost Distribution
st.subheader("Cost Distribution")
fig4, ax4 = plt.subplots()
filtered_df["approx_cost(for two people)"].value_counts().sort_index().plot(kind="bar", ax=ax4)
st.pyplot(fig4)

# 5. Online Order vs Rating
st.subheader("Online Order vs Rating")
fig5, ax5 = plt.subplots()
filtered_df.boxplot(column="rate", by="online_order", ax=ax5)
plt.suptitle("")
st.pyplot(fig5)

# 6. Heatmap (Type vs Online Order)
st.subheader("🔥 Heatmap: Restaurant Type vs Online Order")

pivot = filtered_df.pivot_table(
    index='listed_in(type)',
    columns='online_order',
    aggfunc='size',
    fill_value=0
)

fig6, ax6 = plt.subplots()
sns.heatmap(pivot, annot=True, cmap='YlGnBu', fmt='d', ax=ax6)

st.pyplot(fig6)

# -------------------------------
# Raw Data Toggle
# -------------------------------
if st.checkbox("Show Raw Data"):
    st.dataframe(filtered_df)

# -------------------------------
# Insights Section
# -------------------------------
st.subheader("📊 Insights")

st.markdown(f"""
- Most restaurants fall under **{filtered_df["listed_in(type)"].value_counts().idxmax()}**
- Average rating is around **{round(filtered_df["rate"].mean(),2)}**
- Majority pricing lies in **mid-range segment**
- Higher votes indicate stronger customer engagement
""")