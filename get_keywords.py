"""Module for extracting and visualizing keywords from a DataFrame."""

import pandas as pd
import altair as alt

from analyse_processed_data import load_processed_data


def get_keywords(df: pd.DataFrame) -> pd.DataFrame:
    """Function returns the most used keywords from a title as a pandas Series."""
    keywords = df["title"].str.lower().str.split().explode()
    keywords = keywords.value_counts().reset_index()
    keywords.columns = ["keyword", "count"]
    keywords = keywords[keywords["keyword"].str.len() > 3]
    return keywords

def get_top_keywords_bar_chart(keywords: pd.DataFrame) -> None:
    """Function saves a bar chart of the top 20 keywords."""
    top_keywords = keywords.head(20)
    chart = alt.Chart(top_keywords).mark_bar().encode(
        x=alt.X("keyword", sort="-y", title="Keyword"),
        y=alt.Y("count", title="Count"),
        color=alt.Color("keyword", legend=None)
    ).properties(
        title="Top 20 Most Used Keywords"
    )

    chart.save("charts/top_keywords.png", ppi=200)


if __name__ == "__main__":
    data = load_processed_data()
    common_keywords = get_keywords(data)
    get_top_keywords_bar_chart(common_keywords)
