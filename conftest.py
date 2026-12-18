import pytest
import pandas as pd

@pytest.fixture
def mock_df() -> pd.DataFrame:
    return pd.DataFrame({
        "index": [1, 2, 3],
        "Unnamed: 0": [1, 2, 3],
        "Unnamed: 0.1": [1, 2, 3],
        "book_title": ["Book 1 (aoer2sudas)", "Book 2 (abd aowub.- da)", "Book 3 (asudoa w;das)"],
        "Rating": [5, 4, 3],
        "author_id": [1, 2, 3],
        "Year": [2010, 2021, 2032]
    })