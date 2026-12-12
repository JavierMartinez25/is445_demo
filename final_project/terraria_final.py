import streamlit as st
import altair as alt
import pandas as pd

st.set_page_config(
    page_title="Did Terraria's Updates Bring Players Back?",
    layout="wide"
)

st.title("Did Terraria's Updates Bring Players Back?")
st.caption("By Javier Martinez")

st.write(
    "Terraria is a game where players explore, build, and collect "
    "items. Years after its release, major updates are still giving "
    "players new things to discover. But do those updates bring people "
    "back? I looked at the items introduced in Terraria and Steam player "
    "counts around two major updates: Journey's End in 2020 and Labor "
    "of Love in 2022."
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

# Load the additional dataset from the original downloaded CSV files
player_url = (
    "https://raw.githubusercontent.com/JavierMartinez25/"
    "is445_demo/main/final_project/"
)

player_files = [
    "ragequit-steam-2020-04.csv",
    "ragequit-steam-2020-05.csv",
    "ragequit-steam-2020-06.csv",
    "ragequit-steam-2022-08.csv",
    "ragequit-steam-2022-10.csv",
    "ragequit-steam-2022-11.csv"
]

@st.cache_data
def load_player_data():
    player_data = []

    for file in player_files:
        month_data = pd.read_csv(player_url + file)
        month_data = month_data[month_data["appid"] == 105600]
        player_data.append(month_data)

    players = pd.concat(player_data, ignore_index=True)
    players["peak_players"] = pd.to_numeric(players["peak_players"])
    players = players.sort_values("month")
    players["month_label"] = (
        pd.to_datetime(players["month"]).dt.strftime("%b %Y")
    )
    players["update"] = players["month"].apply(
        lambda month: "Journey's End" if month.startswith("2020")
        else "Labor of Love"
    )

    return players

players = load_player_data()

version_order = sorted(df["version"].unique())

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

category_version_counts = (
    category_df.groupby(["version", "categories"])["id"]
    .nunique()
    .reset_index(name="items")
)


# Contextual visualization 1: Steam player counts
st.header("Did Player Counts Rise Around the Updates?")

st.write(
    "Journey's End came out in May 2020, and Labor of Love arrived "
    "in September 2022. This chart compares the highest numbers of "
    "people playing Terraria on Steam at the same time during selected "
    "months around those updates. These are monthly peaks, not the "
    "total number of people who played."
)

month_order = [
    "Apr 2020", "May 2020", "Jun 2020",
    "Aug 2022", "Oct 2022", "Nov 2022"
]

player_chart = (
    alt.Chart(players)
    .mark_bar()
    .encode(
        x=alt.X(
            "month_label:N",
            sort=month_order,
            title="Month",
            axis=alt.Axis(labelAngle=-30)
        ),
        y=alt.Y(
            "peak_players:Q",
            title="Peak Concurrent Steam Players",
            scale=alt.Scale(zero=True)
        ),
        color=alt.Color(
            "update:N",
            title="Major Update",
            scale=alt.Scale(
                domain=["Journey's End", "Labor of Love"],
                range=["#245C33", "#8B5E34"]
            )
        ),
        tooltip=[
            alt.Tooltip("month_label:N", title="Month"),
            alt.Tooltip("update:N", title="Update"),
            alt.Tooltip("peak_players:Q", title="Peak Players", format=",")
        ]
    )
    .properties(
        width=700,
        height=350,
        title="Peak Terraria Players Around Two Major Updates"
    )
)

st.altair_chart(player_chart, use_container_width=True)

peaks = players.set_index("month")["peak_players"]

st.write(
    f"In May 2020, the monthly peak reached {peaks['2020-05']:,.0f} "
    "players, much higher than the month before Journey's End. "
    f"By June it had fallen to {peaks['2020-06']:,.0f}, but that was "
    "still above April's level. The same general pattern appears "
    "around Labor of Love: October 2022 had a higher peak than "
    "August, followed by a lower peak in November. So the updates "
    "were followed by noticeable bursts of activity, but the peaks "
    "did not stay as high."
)

st.divider()


# Interactive Visualization (kept from the approved project)
st.header("What Types of Items Were Added?")

st.write(
    "The heatmap compares the eight most common item categories "
    "across different game versions. Darker green squares "
    "represent more items. Users can click on a square to "
    "select a game version, and the bar chart below updates "
    "to show the item categories for that version. This makes "
    "it easier to see how different updates added different "
    "types of content."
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

st.write(
    "The heatmap shows what was added to the game, but item counts "
    "alone cannot tell us how many people returned to play. The Steam "
    "data helps us look at the other side of the story: whether more "
    "players were online around these updates."
)

<<<<<<< HEAD
st.markdown(
    "One update that stands out is version 1.2, which was released "
    "in September 2013. This update introduced over 1,000 new items, "
    "along with new areas, enemies, and bosses. This helps explain "
    "why version 1.2 has so many items compared to other updates. "
    "It was a major expansion that gave players much more to "
    "explore and collect. "
    "[Source: Terraria Wiki](https://terraria.wiki.gg/wiki/1.2)"
)

st.markdown(
    "[Source: Terraria Wiki](https://terraria.wiki.gg/wiki/1.2)"
)

=======
>>>>>>> d0616fcda2ab0005e30a113e31f9171b1248fee1
st.divider()


# Contextual visualization 2: compare the later months with before
st.header("Did the Player Count Stay Higher Afterward?")

st.write(
    "A large spike can fade quickly, so I compared one month before "
    "each update with a later month after its release. For Journey's "
    "End, I compared April with June 2020. For Labor of Love, I "
    "compared August with November 2022. This chart shows how much "
    "higher the later monthly peak was in each case."
)

comparison = pd.DataFrame({
    "update": ["Journey's End", "Labor of Love"],
    "before": [peaks["2020-04"], peaks["2022-08"]],
    "later": [peaks["2020-06"], peaks["2022-11"]]
})

comparison["change_percent"] = (
    (comparison["later"] / comparison["before"] - 1) * 100
)

comparison_chart = (
    alt.Chart(comparison)
    .mark_bar(color="#8B5E34")
    .encode(
        x=alt.X(
            "change_percent:Q",
            title="Increase in Monthly Peak Players (%)",
            scale=alt.Scale(zero=True)
        ),
        y=alt.Y(
            "update:N",
            sort=["Journey's End", "Labor of Love"],
            title="Major Update"
        ),
        tooltip=[
            alt.Tooltip("update:N", title="Update"),
            alt.Tooltip("before:Q", title="Before", format=","),
            alt.Tooltip("later:Q", title="Later", format=","),
            alt.Tooltip("change_percent:Q", title="Increase (%)", format=".1f")
        ]
    )
    .properties(
        width=700,
        height=260,
        title="How Much Higher Were the Later Monthly Peaks?"
    )
)

st.altair_chart(comparison_chart, use_container_width=True)

st.write(
    f"The later monthly peak was {comparison.loc[0, 'change_percent']:.1f}% "
    "higher than the earlier one around Journey's End and "
    f"{comparison.loc[1, 'change_percent']:.1f}% higher around Labor "
    "of Love. The months are not equally far from the two release "
    "dates, so this comparison is descriptive rather than a measure "
    "of each update's exact effect."
)

st.divider()

st.header("Conclusion")

st.write(
    "Terraria's two major updates were followed by much higher "
    "monthly Steam player peaks than before release. Journey's End "
    "had the biggest spike in the months I checked, and both updates "
    "still had higher peaks in later months even after their initial "
    "surges faded. That suggests the game attracted renewed activity "
    "around major releases. But these six monthly snapshots cannot "
    "prove the updates caused the increases or show exactly how long "
    "the extra interest lasted."
)

st.divider()

st.header("Data Sources")

st.markdown(
    "- [Terraria Progress Tracker Dataset](https://github.com/Doeschi/Terraria-Progress-Tracker/blob/main/pipeline/data_readable/items.json)\n"
    "- [Dataset Documentation](https://github.com/Doeschi/Terraria-Progress-Tracker/blob/main/pipeline/data_readable/README.md)\n"
    "- [RageQuit.gg Steam Player Data](https://ragequit.gg/steam-charts/data/)\n"
    "- [Terraria Update Release Dates](https://terraria.wiki.gg/wiki/Versions)\n"
    "- [Code for My Visualizations](https://github.com/JavierMartinez25/is445_demo/blob/main/final_project/terraria_final.py)\n\n"
    "I created both supporting visualizations using the original "
    "RageQuit.gg CSV files. The Terraria item dataset comes from "
    "the Terraria Wiki and is licensed under CC BY-NC-SA 4.0. "
    "The RageQuit data reports peak concurrent Steam players, "
    "not total unique players."
)