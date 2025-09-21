import streamlit as st
import pickle
import requests
import time
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

# Your API credentials
API_KEY = '928b3e606b1f205d6aab31b504f80e39'
DEFAULT_POSTER = "https://via.placeholder.com/500x750?text=Poster+Not+Available"


def create_session_with_retries():
    session = requests.Session()
    retry_strategy = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_poster(movie_id):
    url = f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US'

    try:
        session = create_session_with_retries()
        response = session.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get('poster_path'):
            return "https://image.tmdb.org/t/p/w500" + data['poster_path']
        else:
            return None
    except requests.exceptions.RequestException as e:
        return None


def recommend(movie):
    movie_index = movies_import[movies_import['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = [(idx, float(sim)) for idx, sim in
                   sorted(enumerate(distances), key=lambda x: x[1], reverse=True)[1:6]]

    recommended_movies = []
    rc_poster = []

    for idx, sim in movies_list:
        movie_name = movies_import.iloc[idx]['title']
        recommended_movies.append(movie_name)

        movie_id = movies_import.iloc[idx]['movie_id']
        poster = fetch_poster(movie_id)
        rc_poster.append(poster if poster else DEFAULT_POSTER)

        time.sleep(0.1)  # Small delay between requests

    return recommended_movies, rc_poster


# Load data
movies_import = pickle.load(open('movies.pkl', 'rb'))
movie_title = movies_import['title'].values
similarity = pickle.load(open('similarity.pkl', 'rb'))

st.title('Movie Recommender System')

selected_movie_name = st.selectbox('Type out your movie', movie_title)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)

    col1, col2, col3, col4, col5 = st.columns(5)

    for i, col in enumerate([col1, col2, col3, col4, col5]):
        with col:
            st.text(names[i])
            st.image(posters[i])