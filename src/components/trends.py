import streamlit as st
import plotly.express as px
import pandas as pd

def render_trends(data):
    st.header("📈 Season & Scoring Trends")
    st.caption("Insights into how the game has evolved over the years.")
    
    games = data.get('games')
    if games is None:
        st.error("Games data not found.")
        return

    # --- scoring trend ---
    st.subheader("Scoring Evolution")
    # Aggegate metrics per season
    # Calculate total points per game (Home + Away)
    games['TOTAL_PTS'] = games['PTS_home'] + games['PTS_away']
    season_stats = games.groupby('SEASON')['TOTAL_PTS'].mean().reset_index()
    
    fig_score = px.line(season_stats, x='SEASON', y='TOTAL_PTS', 
                        title='Average Total Points per Game (Season-wise)',
                        labels={'TOTAL_PTS': 'Avg Points', 'SEASON': 'Season'},
                        markers=True)
    fig_score.update_layout(hovermode="x unified")
    st.plotly_chart(fig_score, use_container_width=True)

    # --- Home vs Away Performance ---
    st.subheader("Home vs Away Advantage")
    
    # Calculate Win % for Home and Away
    # HOME_TEAM_WINS is 1 if Home wins.
    # We can group by Season and take mean of HOME_TEAM_WINS to get Home Win %
    win_stats = games.groupby('SEASON')['HOME_TEAM_WINS'].mean().reset_index()
    win_stats['Home Win %'] = win_stats['HOME_TEAM_WINS'] * 100
    win_stats['Away Win %'] = (1 - win_stats['HOME_TEAM_WINS']) * 100
    
    # Melt for easier plotting
    win_stats_melted = win_stats.melt(id_vars=['SEASON'], value_vars=['Home Win %', 'Away Win %'], 
                                      var_name='Type', value_name='Win Percentage')
    
    fig_wins = px.bar(win_stats_melted, x='SEASON', y='Win Percentage', color='Type', 
                      title='Home vs Away Win Percentage Over Seasons',
                      barmode='group')
    st.plotly_chart(fig_wins, use_container_width=True)
