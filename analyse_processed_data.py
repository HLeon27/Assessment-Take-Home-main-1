"""A script to analyse book data."""

import logging
import pandas as pd
import altair as alt


stream_handler = logging.StreamHandler()
stream_handler.setLevel(logging.WARNING)

file_handler = logging.FileHandler(".log")
file_handler.setLevel(logging.INFO)

logging.basicConfig(level=logging.INFO,
                    handlers=[stream_handler, file_handler],
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

logger = logging.getLogger("logger.analyse")


def load_processed_data() -> pd.DataFrame:
    """Function loads the processed data from a CSV file."""
    try:
        df = pd.read_csv("data/PROCESSED_DATA.csv")
        logger.info("Successfully loaded processed data.")
        return df
    except Exception as e:
        logger.error("Error loading processed data: %s", e)
        return pd.DataFrame()


def add_decade_column(df: pd.DataFrame) -> pd.DataFrame:
    """Function adds a decade column based on the year column in the DataFrame."""
    try:
        df["decade"] = df["year"].astype("string").str[:3] + "0"
        logger.info("Added decade column.")
    except Exception as e:
        logger.error("Error adding decade column: %s", e)
    return df

def get_decade_releases(df: pd.DataFrame) -> pd.DataFrame:
    """Function returns the number of book releases per decade, 
    normalized by the total number of releases."""
    try:
        df = df.groupby("decade").size().reset_index(name="releases")
        df["releases"] = df["releases"] / df["releases"].sum()
        logger.info("Successfully aggregated by decade")
    except Exception as e:
        logger.error("Error grouping by decade: %s", e)
    return df


def group_by_authors(df: pd.DataFrame) -> pd.DataFrame:
    """Function groups authors based on the number of publications."""
    try:
        df = df.groupby("author_name").size().reset_index(name="publications")
        df = df.sort_values(by="publications", ascending=False)
        logger.info("Successfully grouped by authors")
    except Exception as e:
        logger.error("Error grouping by authors: %s", e)
    return df


def get_decade_releases_pie_chart(df: pd.DataFrame) -> None:
    """Function returns a pie chart of book releases per decade."""
    pie_chart = alt.Chart(df).mark_arc().encode(
        theta=alt.Theta("releases"),
        color=alt.Color("decade", title="Decade")
    ).properties(
        title="Proportion of Books Released Each Decade"
    )
    pie_chart.save("charts/decade_releases.png", ppi=200)


def get_top_authors_bar_chart(df: pd.DataFrame) -> None:
    """Function returns a bar chart of the top authors based on the number of publications."""
    bar_chart = alt.Chart(df.head(10)).mark_bar().encode(
        x=alt.X("author_name", sort=None, title="Author"),
        y=alt.Y("publications", title="Number of Publications"),
        color=alt.Color("author_name", legend=None)
    ).properties(
        title="Top 10 Authors by Number of Publications"
    )
    bar_chart.save("charts/top_authors.png", ppi=200)


if __name__ == "__main__":
    raw_df = load_processed_data()
    raw_df = add_decade_column(raw_df)
    decade_releases_df = get_decade_releases(raw_df)
    get_decade_releases_pie_chart(decade_releases_df)
    top_authors_df = group_by_authors(raw_df)
    get_top_authors_bar_chart(top_authors_df)
