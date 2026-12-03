from flask import Blueprint, render_template

page_bp = Blueprint("pages", __name__)


@page_bp.route("/")
def index():
    return render_template("index.html", active_page="home", page_title="SKYCAST — Real-Time Weather. Smarter Decisions.")


@page_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", active_page="dashboard", page_title="Weather Dashboard — SKYCAST")


@page_bp.route("/live")
def live():
    return render_template("live.html", active_page="live", page_title="Live Weather — SKYCAST")


@page_bp.route("/hourly")
def hourly():
    return render_template("hourly.html", active_page="hourly", page_title="Hourly Forecast — SKYCAST")


@page_bp.route("/forecast")
def forecast():
    return render_template("forecast.html", active_page="forecast", page_title="Five-Day Forecast — SKYCAST")


@page_bp.route("/map")
def weather_map():
    return render_template("map.html", active_page="map", page_title="Weather Map — SKYCAST")


@page_bp.route("/globe")
def globe():
    return render_template("globe.html", active_page="globe", page_title="3D Weather Globe — SKYCAST")


@page_bp.route("/comparison")
def comparison():
    return render_template("comparison.html", active_page="comparison", page_title="City Comparison — SKYCAST")


@page_bp.route("/favourites")
def favourites():
    return render_template("favourites.html", active_page="favourites", page_title="Favourite Cities — SKYCAST")


@page_bp.route("/analytics")
def analytics():
    return render_template("analytics.html", active_page="analytics", page_title="Weather Analytics — SKYCAST")


@page_bp.route("/alerts")
def alerts():
    return render_template("alerts.html", active_page="alerts", page_title="Weather Alerts — SKYCAST")


@page_bp.route("/history")
def history():
    return render_template("history.html", active_page="history", page_title="Weather History — SKYCAST")


@page_bp.route("/settings")
def settings():
    return render_template("settings.html", active_page="settings", page_title="Settings — SKYCAST")


@page_bp.route("/about")
def about():
    return render_template("about.html", active_page="about", page_title="About SKYCAST")
