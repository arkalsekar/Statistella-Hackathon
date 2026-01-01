import pandas as pd
import streamlit as st
import os

# Calculate absolute path to data directory
# Assumes data_loader.py is in src/ and data is in data/ (one level up)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data")

@st.cache_data
def load_data():
    """
    Loads and merges NBA datasets.
    """
    try:
        # Load datasets
        games = pd.read_csv(os.path.join(DATA_PATH, "games.csv"))
        games_details = pd.read_csv(os.path.join(DATA_PATH, "games_details.csv"), low_memory=False)
        players = pd.read_csv(os.path.join(DATA_PATH, "players.csv"))
        ranking = pd.read_csv(os.path.join(DATA_PATH, "ranking.csv"))
        teams = pd.read_csv(os.path.join(DATA_PATH, "teams.csv"))

        # Convert date columns
        games['GAME_DATE_EST'] = pd.to_datetime(games['GAME_DATE_EST'])
        ranking['STANDINGSDATE'] = pd.to_datetime(ranking['STANDINGSDATE'])

        return {
            "games": games,
            "games_details": games_details,
            "players": players,
            "ranking": ranking,
            "teams": teams
        }
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Could not find dataset files in {DATA_PATH}. Error: {e}")
