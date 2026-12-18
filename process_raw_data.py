"""A script to process book data."""

import sqlite3
import argparse
import pandas as pd
import logging

stream_handler = logging.StreamHandler()
stream_handler.setLevel(logging.WARNING)

file_handler = logging.FileHandler(".log")
file_handler.setLevel(logging.INFO)

logging.basicConfig(level=logging.INFO,
                    handlers=[stream_handler, file_handler],
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")


logger = logging.getLogger("logger.transform")


def get_file_from_cli(args=None) -> argparse.Namespace:
    """Function returns the parsed command-line arguments containing the file path."""
    parser = argparse.ArgumentParser(description="Process raw book data.")
    parser.add_argument("-f", "--file", type=str, help="Path to the raw data file.")
    return parser.parse_args(args)


def get_author_name() -> dict:
    """Function returns a dictionary mapping author IDs to author names."""
    try:
        conn = sqlite3.connect("data/authors.db")
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM author")
        authors = cur.fetchall()
        logger.info("Fetched author data from the database.")
    except Exception as e:
        logger.error("Error fetching author data: %s", e)
        raise RuntimeError("Failed to fetch author data.") from e
    finally:
        cur.close()
        conn.close()
    return {author_id: name for author_id, name in authors}


def get_raw_data(file_path: str) -> pd.DataFrame:
    """Function reads the raw data file and returns a DataFrame."""
    logger.info("Reading raw data from file: %s", file_path)
    try:
        df = pd.read_csv(file_path)
        logger.info("Successfully read raw data from file: %s", file_path)
    except Exception as e:
        logger.error("Error reading raw data from file: %s", file_path)
    return df


def drop_unwanted_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Function drops unwanted columns from the DataFrame."""
    columns_to_drop = ["index", "Unnamed: 0", "Unnamed: 0.1", "book_title", "Rating", "author_id", "Year"]
    try:
        df = df.drop(columns=columns_to_drop, errors="ignore")
        logger.info("Dropped unwanted columns: %s", columns_to_drop)
    except Exception as e:
        logger.error("Error dropping unwanted columns: %s", e)
    
    return df


def clean_author_names(df: pd.DataFrame, author_keys: dict) -> pd.DataFrame:
    """Function replaces author IDs with author names in the DataFrame."""
    try:
        df["author_id"] = pd.to_numeric(df["author_id"], errors="coerce")
        df["author_name"] = df["author_id"].map(author_keys)
        df["author_name"] = df["author_name"].astype("string")
        df = df.dropna(subset=["author_name"])
        logger.info("Cleaned author names.")
    except Exception as e:
        logger.error("Error cleaning author names: %s", e)
    
    return df


def clean_book_titles(df: pd.DataFrame) -> pd.DataFrame:
    """Function cleans book titles in the DataFrame."""
    try:
        df["title"] = df["book_title"].astype("string")
        df["title"] = df["title"].str.strip()
        df["title"] = df["title"].str.replace(r"^(.*)\s+\(.*\).*$", r"\1", regex=True)
        df = df.dropna(subset=["title"])
        logger.info("Cleaned book titles.")
    except Exception as e:
        logger.error("Error cleaning book titles: %s", e)
    return df


def clean_rating(df: pd.DataFrame) -> pd.DataFrame:
    """Function cleans the rating column in the DataFrame."""
    try:
        df["Rating"] = df["Rating"].str.strip()
        df["rating"] = df["Rating"].str.replace(",", ".")
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df = df.dropna(subset=["rating"])
        logger.info("Cleaned rating column")
    except Exception as e:
        logger.error("Error cleaning rating column: %s", e)
    return df

def clean_ratings(df: pd.DataFrame) -> pd.DataFrame:
    """Function cleans the ratings column in the DataFrame."""
    try:
        df["ratings"] = df["ratings"].str.strip()
        df["ratings"] = df["ratings"].str.replace("`", "")
        df["ratings"] = pd.to_numeric(df["ratings"], errors="coerce")
        df = df.dropna(subset=["ratings"])
        logger.info("Cleaned ratings column")
    except Exception as e:
        logger.error("Error cleaning ratings column: %s", e)
    return df


def clean_year(df: pd.DataFrame) -> pd.DataFrame:
    """Function cleans the Year released column in the DataFrame."""
    try:
        df["Year released"] = df["Year released"].astype("string")
        df["year"] = df["Year released"].str.strip()
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
        df = df.dropna(subset=["year"])
        logger.info("Cleaned year column")
    except Exception as e:
        logger.error("Error cleaning year column: %s", e)
    return df

def transform() -> pd.DataFrame:
    """Function applies all cleaning transformations to the DataFrame."""
    args = get_file_from_cli()
    df = get_raw_data(args.file)
    author_keys = get_author_name()

    try:
        df = clean_author_names(df, author_keys)
        df = clean_book_titles(df)
        df = clean_rating(df)
        df = clean_ratings(df)
        df = clean_year(df)
        df = drop_unwanted_columns(df)
        df = df.iloc[:, [3, 2, 5, 4, 1]]
        df = df.sort_values(by="rating", ascending=False)
        logger.info("Successfully transformed DataFrame.")
    except Exception as e:
        logger.error("Error transforming DataFrame: %s", e)
    return df

def load_data(df: pd.DataFrame) -> None:
    """Function loads the cleaned DataFrame to a CSV file."""
    try:
        df.to_csv("data/PROCESSED_DATA.csv", index=False)
        logger.info("Successfully loaded data to PROCESSED_DATA.csv")
    except Exception as e:
        logger.error("Error loading data: %s", e)

if __name__ == "__main__":
    cleaned_df = transform()
    print(cleaned_df)
    load_data(cleaned_df)