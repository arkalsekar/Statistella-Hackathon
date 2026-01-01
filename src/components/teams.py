import streamlit as st
import plotly.express as px
import pandas as pd

def render_teams(data, selected_season):
    st.header("🛡️ Team Analysis")
    st.caption(f"Performance analysis for Season {selected_season}")

    games = data.get('games')
    teams = data.get('teams')
    ranking = data.get('ranking')

    if games is None or teams is None:
        st.error("Data missing")
        return
        
    # Filter games by season
    season_games = games[games['SEASON'] == selected_season]
    
    if season_games.empty:
        st.warning(f"No games found for season {selected_season}")
        return

    # Get List of Teams present in this season
    # We can get unique team IDs from home and away
    team_ids = set(season_games['HOME_TEAM_ID'].unique()) | set(season_games['VISITOR_TEAM_ID'].unique())
    
    # Map ID to Name
    teams_map = teams.set_index('TEAM_ID')[['NICKNAME', 'ABBREVIATION', 'CITY']]
    teams_map['FULL_NAME'] = teams_map['CITY'] + ' ' + teams_map['NICKNAME']
    
    # Filter teams df to only those in this season
    available_teams = teams_map.loc[list(team_ids)]
    available_teams = available_teams.sort_values('FULL_NAME')
    
    # Team Selector
    team_names = available_teams['FULL_NAME'].tolist()
    selected_team_name = st.selectbox("Select Team", team_names)
    
    # Get Selected Team ID
    selected_team_id = available_teams[available_teams['FULL_NAME'] == selected_team_name].index[0]
    
    # --- Team Stats Analysis ---
    
    # Filter games for this team
    team_games_home = season_games[season_games['HOME_TEAM_ID'] == selected_team_id]
    team_games_away = season_games[season_games['VISITOR_TEAM_ID'] == selected_team_id]
    
    # Calculate Wins/Losses
    home_wins = team_games_home['HOME_TEAM_WINS'].sum()
    home_losses = len(team_games_home) - home_wins
    away_wins = (1 - team_games_away['HOME_TEAM_WINS']).sum() # 0 is away win
    away_losses = len(team_games_away) - away_wins
    
    total_wins = home_wins + away_wins
    total_losses = home_losses + away_losses
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Record", f"{int(total_wins)} - {int(total_losses)}")
    col2.metric("Home Record", f"{int(home_wins)} - {int(home_losses)}")
    col3.metric("Away Record", f"{int(away_wins)} - {int(away_losses)}")
    
    # --- Scoring Distribution ---
    st.subheader("Scoring Distribution")
    
    # Combine Home and Away points for the team
    points_scored = pd.concat([team_games_home['PTS_home'], team_games_away['PTS_away']])
    points_allowed = pd.concat([team_games_home['PTS_away'], team_games_away['PTS_home']])
    
    hist_data = pd.DataFrame({'Points Scored': points_scored, 'Points Allowed': points_allowed})
    
    fig_hist = px.histogram(hist_data, barmode='overlay', title=f"Points Scored vs Allowed Distribution ({selected_season})")
    st.plotly_chart(fig_hist, use_container_width=True)
    
    # --- Last 5 Games ---
    # --- Last 5 Games ---
    st.subheader("Recent Games")
    
    # Create copies to avoid SettingWithCopyWarning
    team_games_home = team_games_home.copy()
    team_games_away = team_games_away.copy()

    # Create mapping for opponent names
    id_to_abbr = teams.set_index('TEAM_ID')['ABBREVIATION'].to_dict()

    # Construct Matchup for Home Games (vs Opponent)
    team_games_home['OPPONENT_ID'] = team_games_home['VISITOR_TEAM_ID']
    team_games_home['MATCHUP'] = team_games_home['VISITOR_TEAM_ID'].map(id_to_abbr).apply(lambda x: f"vs {x}")
    team_games_home['Location'] = 'Home'
    
    # Construct Matchup for Away Games (@ Opponent)
    team_games_away['OPPONENT_ID'] = team_games_away['HOME_TEAM_ID']
    team_games_away['MATCHUP'] = team_games_away['HOME_TEAM_ID'].map(id_to_abbr).apply(lambda x: f"@ {x}")
    team_games_away['Location'] = 'Away'

    # Concatenate
    cols_to_keep = ['GAME_DATE_EST', 'MATCHUP', 'PTS_home', 'PTS_away', 'HOME_TEAM_WINS', 'Location']
    all_team_games = pd.concat([
        team_games_home[cols_to_keep],
        team_games_away[cols_to_keep]
    ]).sort_values('GAME_DATE_EST', ascending=False)
    
    # Determine Result
    def get_result(row):
        if row['Location'] == 'Home':
            return 'W' if row['HOME_TEAM_WINS'] == 1 else 'L'
        else:
            return 'W' if row['HOME_TEAM_WINS'] == 0 else 'L'

    all_team_games['Result'] = all_team_games.apply(get_result, axis=1)
    
    st.dataframe(all_team_games[['GAME_DATE_EST', 'MATCHUP', 'Result', 'Location']].head(5), hide_index=True)

