# SKYCAST — Real-Time Weather. Smarter Decisions.

A premium 3D weather intelligence platform built with **Flask**, **Three.js**, **Chart.js**, **Leaflet**, and the **OpenWeather API**.

## Features

- **Intro Video Hero**: Plays `static/video/intro.mp4` first on the landing page with unmute and skip controls.
- **Weather-Reactive 3D Background**: Three.js atmospheric particles adapt to live sun, clouds, rain, snow, thunderstorms, and night conditions.
- **Interactive 3D Weather Globe**: Rotating 3D Earth with clickable city markers.
- **14 Functional Pages**: Home, Dashboard, Live Weather, Hourly Forecast, 5-Day Forecast, Weather Map, 3D Globe, City Comparison, Favourites, Analytics, Alerts, History, Settings, and About.
- **Smart Utilities**: Celsius/Fahrenheit/Kelvin converter, English/Tamil interface, Light/Dark themes, JSON export, Print-to-PDF, Geolocation, and Browser Notifications.

## Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your OpenWeather API key:
   ```env
   OPENWEATHER_API_KEY=your_actual_openweather_api_key
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://localhost:5000` in your browser.

## Running Tests

```bash
python -m pytest -v
```

## Render Deployment

1. Push this repository to GitHub (ensure `.env` is not committed).
2. Create a new **Web Service** on Render connected to your repository.
3. Set **Build Command**: `pip install -r requirements.txt`
4. Set **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
5. Add Environment Variable `OPENWEATHER_API_KEY` in the Render dashboard.
