import plotly.express as px
import pandas as pd
import streamlit as st

def plot_win_rate_by_difficulty(games_df: pd.DataFrame):
    if games_df.empty or 'difficulty' not in games_df.columns:
        return st.warning("Not enough data to display Win Rate by Difficulty")
        
    finished = games_df[games_df['result'].notna()]
    if finished.empty:
         return st.warning("No finished games yet.")
         
    stats = finished.groupby('difficulty')['result'].value_counts().unstack().fillna(0)
    
    # Calculate win rate
    if 'win' not in stats.columns:
        stats['win'] = 0
    if 'loss' not in stats.columns:
        stats['loss'] = 0
        
    stats['total'] = stats['win'] + stats['loss']
    stats['win_rate'] = (stats['win'] / stats['total']) * 100
    stats = stats.reset_index()

    fig = px.bar(
        stats, 
        x='difficulty', 
        y='win_rate', 
        title='Win Rate by Difficulty (%)', 
        color_discrete_sequence=['#238636'],
        text_auto='.1f'
    )
    fig.update_layout(yaxis_title="Win Rate %", xaxis_title="Difficulty")
    st.plotly_chart(fig, use_container_width=True)

def plot_attempts_distribution(games_df: pd.DataFrame):
    if games_df.empty or 'attempts_used' not in games_df.columns:
        return None
        
    fig = px.histogram(
        games_df, 
        x="attempts_used", 
        title="Distribution of Attempts Used",
        nbins=10,
        color_discrete_sequence=['#ebb305']
    )
    fig.update_layout(xaxis_title="Attempts Used", yaxis_title="Count of Games")
    st.plotly_chart(fig, use_container_width=True)

def plot_letter_behavior(guesses_df: pd.DataFrame):
    if guesses_df.empty:
        return st.warning("No letter tracking data available.")
        
    freq = guesses_df.groupby(['letter', 'correct']).size().reset_index(name='count')
    # Create side by side bar chart of correct vs incorrect letter usages
    if freq.empty:
        return None
        
    fig = px.bar(
        freq, 
        x="letter", 
        y="count", 
        color="correct", 
        title="Letter Usage & Accuracy",
        color_discrete_map={True: '#238636', False: '#f85149'}
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_games_over_time(games_df: pd.DataFrame):
    if games_df.empty or 'started_at' not in games_df.columns:
        return None
        
    games_df['date'] = pd.to_datetime(games_df['started_at']).dt.date
    daily = games_df.groupby('date').size().reset_index(name='games_played')
    
    fig = px.line(
        daily, 
        x="date", 
        y="games_played", 
        title="Games Played Over Time",
        markers=True,
        color_discrete_sequence=['#58a6ff']
    )
    st.plotly_chart(fig, use_container_width=True)
