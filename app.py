from flask import Flask, render_template, request, jsonify
import pickle
import pandas as pd
import numpy as np
import os
import requests

app = Flask(__name__)

# Load model components
MODEL_PATH = './models/recommendation_model.pkl'
TITLES_PATH = './models/movie_titles.pkl'

if not os.path.exists(MODEL_PATH) or not os.path.exists(TITLES_PATH):
    raise FileNotFoundError("Model files not found. Please run the preprocessing notebook first.")

with open(MODEL_PATH, 'rb') as f:
    model_components = pickle.load(f)

with open(TITLES_PATH, 'rb') as f:
    movie_titles = pickle.load(f)

# Extract components
tfidf = model_components['tfidf_vectorizer']
cosine_sim_matrix = model_components['cosine_similarity_matrix']
movie_data = model_components['movie_data']

# ========================
# 🔑 TMDB CONFIGURATION
# ========================
TMDB_API_KEY = os.getenv('TMDB_API_KEY', '225a24e03ab595041b91c66246eb0360')  # Replace or set env var
TMDB_BASE_URL = "https://api.themoviedb.org/3"
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"

def get_tmdb_poster_path(movie_title, movie_id=None):
    """
    Fetch poster path from TMDB by movie title (or ID if available)
    Returns full poster URL or placeholder if not found
    """
    try:
        # First, try searching by title
        search_url = f"{TMDB_BASE_URL}/search/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'query': movie_title,
            'include_adult': 'false',
            'language': 'en-US',
            'page': 1
        }

        response = requests.get(search_url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        if data['results']:
            # Get first result
            poster_path = data['results'][0].get('poster_path')
            if poster_path:
                return POSTER_BASE_URL + poster_path

        return "https://via.placeholder.com/500x750?text=No+Poster+Available"

    except Exception as e:
        print(f"Error fetching poster for '{movie_title}': {e}")
        return "https://via.placeholder.com/500x750?text=Error+Loading+Poster"

def get_movie_recommendations(movie_title, num_recommendations=5, similarity_threshold=0.1):
    """
    Get movie recommendations based on content similarity + poster URLs
    """
    try:
        # Find the movie index
        movie_indices = movie_data[movie_data['title'].str.contains(movie_title, case=False, na=False)].index
        
        if len(movie_indices) == 0:
            return []
        
        movie_idx = movie_indices[0]
        
        # Get similarity scores
        similarity_scores = list(enumerate(cosine_sim_matrix[movie_idx]))
        
        # Sort by similarity score (excluding the movie itself)
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)[1:]
        
        # Filter by threshold and limit results
        filtered_scores = [(idx, score) for idx, score in similarity_scores 
                          if score >= similarity_threshold][:num_recommendations]
        
        # Prepare recommendations
        recommendations = []
        for idx, score in filtered_scores:
            title = movie_data.iloc[idx]['title']
            movie_id = int(movie_data.iloc[idx]['movie_id'])
            poster_url = get_tmdb_poster_path(title)  # 👈 Fetch poster!
            
            recommendations.append({
                'title': title,
                'similarity_score': round(score, 4),
                'movie_id': movie_id,
                'poster_url': poster_url
            })
        
        return recommendations
    
    except Exception as e:
        print(f"Error in get_movie_recommendations: {e}")
        return []

@app.route('/')
def index():
    return render_template('index.html', movie_titles=movie_titles[:50])

@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    search = request.args.get('q', '').lower()
    if not search:
        return jsonify([])
    
    matches = [title for title in movie_titles if search in title.lower()]
    return jsonify(matches[:10])

@app.route('/recommend', methods=['POST'])
def recommend():
    movie_title = request.form.get('movie_title', '').strip()
    if not movie_title:
        return jsonify({'error': 'No movie title provided'}), 400
    
    recommendations = get_movie_recommendations(movie_title, num_recommendations=8)
    
    if not recommendations:
        return jsonify({'error': f"No recommendations found for '{movie_title}'"}), 404
    
    return jsonify({'recommendations': recommendations})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))  # fallback to 8000 locally
    app.run(host="0.0.0.0", port=port, debug=True)