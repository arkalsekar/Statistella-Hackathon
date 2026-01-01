import streamlit as st
import plotly.express as px
import pandas as pd

def render_players(data, selected_season):
    st.header("👤 Player Insights")
    st.caption(f"Player performance metrics for Season {selected_season}")
    
    games = data.get('games')
    games_details = data.get('games_details')
    
    if games is None or games_details is None:
        st.error("Data missing")
        return
        
    # Filter games by season to get Game IDs
    season_games = games[games['SEASON'] == selected_season]
    season_game_ids = season_games['GAME_ID'].unique()
    
    if len(season_game_ids) == 0:
        st.warning("No games found for this season.")
        return

    # Filter details by game ids
    # This might be slow if dataset is huge, but let's see
    # optimize by checking if 'SEASON' exists in details? No, it doesn't.
    season_details = games_details[games_details['GAME_ID'].isin(season_game_ids)]
    
    # --- Top Performers ---
    st.subheader("Top Performers (Avg per Game)")
    
    # Aggregate
    # Filter out players with few games? e.g. < 5
    player_stats = season_details.groupby(['PLAYER_ID', 'PLAYER_NAME'])[['PTS', 'AST', 'REB']].mean().reset_index()
    game_counts = season_details.groupby(['PLAYER_ID', 'PLAYER_NAME']).size().reset_index(name='Games Played')
    
    player_stats = player_stats.merge(game_counts, on=['PLAYER_ID', 'PLAYER_NAME'])
    
    # Filter for significant playtime?
    player_stats = player_stats[player_stats['Games Played'] > 5]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Top Scorers (PTS)**")
        top_pts = player_stats.sort_values('PTS', ascending=False).head(5)
        st.dataframe(top_pts[['PLAYER_NAME', 'PTS']], hide_index=True)

    with col2:
        st.markdown("**Top Assists (AST)**")
        top_ast = player_stats.sort_values('AST', ascending=False).head(5)
        st.dataframe(top_ast[['PLAYER_NAME', 'AST']], hide_index=True)

    with col3:
        st.markdown("**Top Rebounders (REB)**")
        top_reb = player_stats.sort_values('REB', ascending=False).head(5)
        st.dataframe(top_reb[['PLAYER_NAME', 'REB']], hide_index=True)
        
    # --- Individual Player Analysis ---
    st.markdown("---")
    st.subheader("Player Search")
    
    all_players = sorted(season_details['PLAYER_NAME'].dropna().unique())
    selected_player = st.selectbox("Select Player", all_players)
    
    if selected_player:
        p_data = season_details[season_details['PLAYER_NAME'] == selected_player]
        
        # Merge with Game Date to show trend over time
        # p_data has GAME_ID. season_games has GAME_ID and GAME_DATE_EST.
        p_data = p_data.merge(season_games[['GAME_ID', 'GAME_DATE_EST']], on='GAME_ID')
        p_data = p_data.sort_values('GAME_DATE_EST')
        
        # Stats Over Time
        fig_trend = px.line(p_data, x='GAME_DATE_EST', y=['PTS', 'AST', 'REB'], 
                            title=f"{selected_player} - Stats Over Time ({selected_season})",
                            markers=True)
        st.plotly_chart(fig_trend, use_container_width=True)

