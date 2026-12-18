import pytest
from unittest.mock import patch, MagicMock
import pandas as pd

from process_raw_data import (get_file_from_cli, 
                              get_author_name, 
                              get_raw_data, 
                              drop_unwanted_columns, 
                              clean_author_names)

@patch("process_raw_data.input", return_value="test_file.csv")
def test_get_file_from_cli(mock_input):
    assert get_file_from_cli(["-f", "test_file.csv"]).file == "test_file.csv"

@patch("process_raw_data.sqlite3.connect")
def test_get_author_name_calls_db_file(mock_connect):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_connect.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchall.return_value = [(1, "Author 1"), (2, "Author 2")]

    result = get_author_name()

    mock_connect.assert_called_once_with("data/authors.db")
    mock_cursor.execute.assert_called_once_with("SELECT id, name FROM author")
    assert result == {1: "Author 1", 2: "Author 2"}

@patch("process_raw_data.pd.read_csv")
def test_get_raw_data_reads_file(mock_read_csv):
    mock_df = MagicMock()
    mock_read_csv.return_value = mock_df

    result = get_raw_data("test_file.csv")

    mock_read_csv.assert_called_once_with("test_file.csv")
    assert result == mock_df