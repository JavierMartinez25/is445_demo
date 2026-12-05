import streamlit as st
import altair as alt
import pandas as pd

st.set_page_config(
    page_title="Terraria Through the Updates",
    layout="wide"
)

st.title("Terraria Through the Updates")
st.caption("By Javier Martinez")

st.write(
    "Terraria is a game where players explore, build, and collect items. Over the years, updates have added more content to the game. I wanted to explore which updates introduced the most items and what types of items were added."
)

data_url = (
    "https://raw.githubusercontent.com/Doeschi/"
    "Terraria-Progress-Tracker/main/pipeline/"
    "data_readable/items.json"
)

@st.cache_data
def load_data():
    df = pd.read_json(data_url)

    df = df.dropna(subset=["version"]).copy()
    df["version"] = df["version"].astype(str)

    return df

df = load_data()

version_order = sorted(df["version"].unique())

version_counts = (
    df.groupby("version")["id"]
    .nunique()
    .reset_index(name="items")
)

category_df = df.explode("categories")
category_df = category_df.dropna(subset=["categories"])

top_categories = (
    category_df["categories"]
    .value_counts()
    .head(8)
    .index.tolist()
)

category_df = category_df[
    category_df["categories"].isin(top_categories)
]

category_counts = (
    category_df.groupby("categories")["id"]
    .nunique()
    .reset_index(name="items")
    .sort_values("items", ascending=False)
)

category_version_counts = (
    category_df.groupby(["version", "categories"])["id"]
    .nunique()
    .reset_index(name="items")
)

st.header("Which Terraria Updates Added the Most Items?")

version_chart = (
    alt.Chart(version_counts)
    .mark_bar(color="#245C33")
    .encode(
        x=alt.X(
            "version:N",
            sort=version_order,
            title="Game Version",
            axis=alt.Axis(labelAngle=-45)
        ),
        y=alt.Y(
            "items:Q",
            title="Number of Items",
            scale=alt.Scale(zero=True)
        ),
        tooltip=[
            alt.Tooltip("version:N", title="Game Version"),
            alt.Tooltip("items:Q", title="Items")
        ]
    )
    .properties(
        width=700,
        height=350,
        title="Items Introduced by Game Version"
    )
)

st.write(
    "The first chart compares how many items were introduced in different Terraria updates. I used a bar chart because it makes it easier to see which versions added the most content. Version 1.2 stands out with over 2,000 items, which is much higher than the other updates. Versions 1.3 and 1.4.0 also introduced a large number of items, while some smaller updates added much less. This shows that Terraria's updates have varied a lot in size. However, the number of items alone doesn't tell us what kinds of content were added, which is what I wanted to explore next."
)

st.altair_chart(version_chart, use_container_width=True)

st.divider()

st.header("What Types of Items Were Added?")

st.write(
    "The heatmap takes a closer look at the eight most common item categories across different Terraria updates. These include things like weapons, furniture, accessories, and crafting materials, which players use to create other items. Each square represents the number of items from a category introduced in a particular version. I used a light-to-dark green color scale because it makes larger numbers easier to identify while matching Terraria's forest theme. Users can click on a square to select a game version, and the bar chart below will update to show the item categories for that version. This makes it easier to see how the types of content added to the game have changed over time."
)

click = alt.selection_point(
    fields=["version"],
    empty=True,
    clear="dblclick"
)

heatmap = (
    alt.Chart(category_version_counts)
    .mark_rect()
    .encode(
        x=alt.X(
            "version:N",
            sort=version_order,
            title="Game Version",
            axis=alt.Axis(labelAngle=-45)
        ),
        y=alt.Y(
            "categories:N",
            sort=top_categories,
            title="Item Category"
        ),
        color=alt.Color(
            "items:Q",
            title="Number of Items",
            scale=alt.Scale(
                range=["#F2E8C9", "#A5C977", "#245C33"]
            )
        ),
        opacity=alt.condition(
            click,
            alt.value(1),
            alt.value(0.35)
        ),
        tooltip=[
            alt.Tooltip("version:N", title="Game Version"),
            alt.Tooltip("categories:N", title="Category"),
            alt.Tooltip("items:Q", title="Items")
        ]
    )
    .properties(
        width=700,
        height=320,
        title="Item Categories Across Game Versions"
    )
    .add_params(click)
)

linked_bars = (
    alt.Chart(category_version_counts)
    .mark_bar(color="#8B5E34")
    .encode(
        x=alt.X(
            "sum(items):Q",
            title="Number of Items",
            scale=alt.Scale(zero=True)
        ),
        y=alt.Y(
            "categories:N",
            sort=top_categories,
            title="Item Category"
        ),
        tooltip=[
            alt.Tooltip("categories:N", title="Category"),
            alt.Tooltip("sum(items):Q", title="Items")
        ]
    )
    .transform_filter(click)
    .properties(
        width=700,
        height=300,
        title="Item Categories in the Selected Version"
    )
)

st.info(
    "Click on a square in the heatmap to update the bar chart. "
    "Double-click to clear the selection and return to all versions."
)

chart = alt.vconcat(
    heatmap,
    linked_bars,
    spacing=35
)

st.altair_chart(chart, use_container_width=True)

st.divider()

st.header("Which Item Categories Are Most Common?")

st.write(
    "The final chart shows the eight most common item categories in Terraria across all the updates in the dataset. Furniture has the highest number of items, followed by crafting materials. I used a horizontal bar chart because it makes comparing the categories easier, especially since some have longer names. I also used earthy brown colors to match the game's overall theme. One thing to keep in mind is that some items belong to more than one category, so the totals can overlap. Looking at all three visualizations together gives a better understanding of how Terraria has expanded and what types of content make up the game."
)

category_chart = (
    alt.Chart(category_counts)
    .mark_bar(color="#8B5E34")
    .encode(
        x=alt.X(
            "items:Q",
            title="Number of Items",
            scale=alt.Scale(zero=True)
        ),
        y=alt.Y(
            "categories:N",
            sort="-x",
            title="Item Category"
        ),
        tooltip=[
            alt.Tooltip("categories:N", title="Category"),
            alt.Tooltip("items:Q", title="Items")
        ]
    )
    .properties(
        width=700,
        height=350,
        title="Top 8 Terraria Item Categories"
    )
)

st.altair_chart(category_chart, use_container_width=True)

st.divider()

st.header("Data Sources")

st.markdown(
    "- [Terraria Progress Tracker Dataset](https://github.com/Doeschi/Terraria-Progress-Tracker/blob/main/pipeline/data_readable/items.json)\n"
    "- [Dataset Documentation](https://github.com/Doeschi/Terraria-Progress-Tracker/blob/main/pipeline/data_readable/README.md)\n"
    "- [Terraria Wiki](https://terraria.wiki.gg/)\n\n"
    "Both contextual visualizations were created by me using "
    "Python, pandas, and Altair. The code for both charts is "
    "available in my [GitHub repository](https://github.com/JavierMartinez25/is445_demo/blob/main/final_project/terraria_final.py).\n\n"
    "The dataset is derived from the Terraria Wiki and uses "
    "the CC BY-NC-SA 4.0 license.")