import streamlit as st
from data_loader import load_data
from components import trends, teams, players

# Page Config
st.set_page_config(page_title="NBA Analytics Dashboard", layout="wide", page_icon="🏀")

# Title
st.title("🏀 NBA Analytics Dashboard")

def main():
    with st.spinner("Loading Data..."):
        try:
            data = load_data()
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return

    # Sidebar Filters
    st.sidebar.header("Filters")
    
    # Get unique seasons and sort
    if 'games' in data:
        all_seasons = sorted(data['games']['SEASON'].unique(), reverse=True)
        selected_season = st.sidebar.selectbox("Select Season", all_seasons, index=0)
    else:
        selected_season = None

    # Navigation Tabs
    tab1, tab2, tab3 = st.tabs(["📈 Overview & Trends", "🛡️ Teams", "👤 Players"])

    with tab1:
        trends.render_trends(data)

    with tab2:
        teams.render_teams(data, selected_season)

    with tab3:
        players.render_players(data, selected_season)

if __name__ == "__main__":
    main()
