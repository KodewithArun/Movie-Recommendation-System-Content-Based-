# Movie Recommendation System (Content-Based)

A Flask web app that recommends similar movies using a content-based approach (TF-IDF + cosine similarity) on TMDB movie metadata. Includes live posters fetched from TMDB.

![App UI Preview](Systemui.png)

## Features
- Content-based recommendations using TF-IDF and cosine similarity
- Fast autocomplete for movie search
- Poster images via TMDB API
- Simple Flask UI

## Tech Stack
- Python, Flask
- scikit-learn, pandas, numpy
- TMDB API for posters
- Gunicorn for production serving
- Docker for containerization

## Project Structure
```
.
├─ app.py
├─ data/
│  ├─ tmdb_5000_movies.csv
│  └─ tmdb_5000_credits.csv
├─ models/
│  ├─ recommendation_model.pkl
│  └─ movie_titles.pkl
├─ templates/
│  └─ index.html
├─ static/
│  └─ images/
├─ requirements.txt
└─ Dockerfile
```

## Prerequisites
- Python 3.10+ (if running locally without Docker)
- A TMDB API Key (optional, improves poster results)

Set the environment variable:
```bash
# Linux/macOS
export TMDB_API_KEY=your_tmdb_api_key
# Windows (PowerShell)
$env:TMDB_API_KEY="your_tmdb_api_key"
```

## Local Development (without Docker)
```bash
python -m venv .venv
# Windows PowerShell
. .venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```
App will run on http://127.0.0.1:5000 by default (Flask dev server).

Note: Ensure `models/recommendation_model.pkl` and `models/movie_titles.pkl` exist. If not, open the notebooks in `notebook/` to generate them.

## Docker
Build the image:
```bash
docker build -t movie-recommender:latest .
```
Run the container (Gunicorn on port 8000):
```powershell
# Windows PowerShell
docker run --rm -p 8000:8000 -e TMDB_API_KEY=$env:TMDB_API_KEY movie-recommender:latest
```
```bash
# macOS/Linux bash/zsh
docker run --rm -p 8000:8000 -e TMDB_API_KEY=$TMDB_API_KEY movie-recommender:latest
```
Open http://localhost:8000 in your browser (not 0.0.0.0).

### Docker Compose (optional)
```bash
docker compose up --build
```
This uses `docker-compose.yml` to pass the API key and expose port 8000.

## Environment Variables
- TMDB_API_KEY: API key for TMDB. If not set, the app falls back to a default in `app.py`, but you should set your own.

## Endpoints
- GET `/`: Render the UI
- GET `/autocomplete?q=`: JSON list of titles
- POST `/recommend`: JSON recommendations for a provided `movie_title`

## Troubleshooting
- Models not found: Ensure `models/` contains the `.pkl` files. Re-run the preprocessing notebook if missing.
- TMDB posters not showing: Ensure `TMDB_API_KEY` is valid and network allows `api.themoviedb.org`.
- Ports: If 8000 is in use, set `-e PORT=8080 -p 8080:8080` when running Docker.

## License
MIT
