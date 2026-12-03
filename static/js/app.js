/**
 * SKYCAST Core Frontend Controller
 */
window.SKYCAST = (function () {
  const DEFAULT_CITY = "Chennai";

  const I18N = {
    en: {
      tagline: "Real-Time Weather. Smarter Decisions.",
      searchPlaceholder: "Search city (e.g. Chennai, London, Tokyo)...",
      exploreWeather: "Explore Weather",
      feelsLike: "Feels Like",
      humidity: "Humidity",
      wind: "Wind Speed",
      pressure: "Pressure",
      visibility: "Visibility",
      sunrise: "Sunrise",
      sunset: "Sunset",
      recommendations: "Smart Recommendations",
      disclaimer: "General suggestions based on current weather, not official emergency warnings.",
    },
    ta: {
      tagline: "நிகழ்நேர வானிலை. சிறந்த முடிவுகள்.",
      searchPlaceholder: "நகரத்தைத் தேடுங்கள் (எ.கா. சென்னை, லண்டன்)...",
      exploreWeather: "வானிலையைப் பார்க்க",
      feelsLike: "உணரும் வெப்பம்",
      humidity: "ஈரப்பதம்",
      wind: "காற்றின் வேகம்",
      pressure: "அழுத்தம்",
      visibility: "பார்வைத் திறன்",
      sunrise: "சூரிய உதயம்",
      sunset: "சூரிய அஸ்தமனம்",
      recommendations: "வானிலை ஆலோசனைகள்",
      disclaimer: "தற்போதைய வானிலையின் அடிப்படையிலான பொதுவான பரிந்துரைகள் மட்டுமே.",
    },
  };

  function getUnit() {
    return localStorage.getItem("skycast_unit") || "C";
  }

  function setUnit(unit) {
    localStorage.setItem("skycast_unit", unit);
    window.dispatchEvent(new CustomEvent("skycast:unitChange", { detail: unit }));
  }

  function formatTemp(celsius) {
    if (celsius === null || celsius === undefined || Number.isNaN(Number(celsius))) return "--";
    const c = Number(celsius);
    const unit = getUnit();
    if (unit === "F") return `${Math.round((c * 9) / 5 + 32)}°F`;
    if (unit === "K") return `${Math.round(c + 273.15)} K`;
    return `${Math.round(c)}°C`;
  }

  function getCity() {
    const params = new URLSearchParams(window.location.search);
    return params.get("city") || localStorage.getItem("skycast_city") || DEFAULT_CITY;
  }

  function setCity(city) {
    if (!city) return;
    localStorage.setItem("skycast_city", city);
  }

  function getLang() {
    return localStorage.getItem("skycast_lang") || "en";
  }

  function setLang(lang) {
    localStorage.setItem("skycast_lang", lang);
    applyTranslations();
  }

  function t(key) {
    const lang = getLang();
    return (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  }

  function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      el.setAttribute("placeholder", t(key));
    });
  }

  function initTheme() {
    const saved = localStorage.getItem("skycast_theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
  }

  function toggleTheme() {
    const current = document.documentElement.getAttribute("data-theme") || "dark";
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("skycast_theme", next);
  }

  async function apiGet(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  function formatTime(unixSec, tzOffset = 0) {
    if (!unixSec) return "--:--";
    const date = new Date((unixSec + tzOffset) * 1000);
    return date.toUTCString().slice(17, 22);
  }

  function setupAutocomplete(inputId, listId, onSelect) {
    const input = document.getElementById(inputId);
    const list = document.getElementById(listId);
    if (!input || !list) return;

    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      const q = input.value.trim();
      if (q.length < 2) {
        list.innerHTML = "";
        list.classList.add("d-none");
        return;
      }
      timer = setTimeout(async () => {
        try {
          const data = await apiGet(`/api/geocode?city=${encodeURIComponent(q)}`);
          if (!data.results || data.results.length === 0) {
            list.classList.add("d-none");
            return;
          }
          list.innerHTML = data.results
            .map(
              (r) =>
                `<div class="autocomplete-item" data-city="${r.name}">${r.display_name}</div>`
            )
            .join("");
          list.classList.remove("d-none");
          list.querySelectorAll(".autocomplete-item").forEach((item) => {
            item.addEventListener("click", () => {
              const chosen = item.getAttribute("data-city");
              input.value = chosen;
              list.classList.add("d-none");
              if (onSelect) onSelect(chosen);
            });
          });
        } catch {
          list.classList.add("d-none");
        }
      }, 300);
    });

    document.addEventListener("click", (e) => {
      if (!input.contains(e.target) && !list.contains(e.target)) {
        list.classList.add("d-none");
      }
    });
  }

  function detectLocation(callback) {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const data = await apiGet(
            `/api/weather/coordinates?lat=${pos.coords.latitude}&lon=${pos.coords.longitude}`
          );
          setCity(data.city);
          if (callback) callback(data);
        } catch (err) {
          alert(err.message);
        }
      },
      () => {
        alert("Location permission denied. You can search for any city manually.");
      }
    );
  }

  function exportJSON(data, filename = "skycast-weather-report.json") {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  function shareWeather(city, tempText, condition) {
    const text = `SKYCAST Weather for ${city}: ${tempText} (${condition}) — Real-Time Weather. Smarter Decisions.`;
    if (navigator.share) {
      navigator.share({ title: "SKYCAST Weather", text, url: window.location.href }).catch(() => {});
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(text);
      alert("Weather summary copied to clipboard!");
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    applyTranslations();
  });

  return {
    getUnit,
    setUnit,
    formatTemp,
    getCity,
    setCity,
    getLang,
    setLang,
    t,
    toggleTheme,
    apiGet,
    formatTime,
    setupAutocomplete,
    detectLocation,
    exportJSON,
    shareWeather,
  };
})();
