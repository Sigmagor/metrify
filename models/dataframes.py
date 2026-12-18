import pandas as pd

from db.queries import fetch_plays


def get_plays_df():
    data = fetch_plays()
    df = pd.DataFrame(data)
    if not df.empty:
        df['played_at'] = pd.to_datetime(df['played_at'])
        df['hours'] = df['ms_played'] / 3600000
    return df
