document.addEventListener('DOMContentLoaded', () => {
    const cityInput = document.getElementById('cityInput');
    const interestsInput = document.getElementById('interestsInput');
    const searchBtn = document.getElementById('searchBtn');
    const loadingDiv = document.getElementById('loading');
    const resultDiv = document.getElementById('result');
    const errorDiv = document.getElementById('error');
    const errorMessage = document.getElementById('errorMessage');

    // Elements to update
    const cityNameEl = document.getElementById('cityName');
    const temperatureEl = document.getElementById('temperature');
    const weatherConditionEl = document.getElementById('weatherCondition');
    const aqiEl = document.getElementById('aqi');
    const tomorrowForecastEl = document.getElementById('tomorrowForecast');
    const cityUpdatesEl = document.getElementById('cityUpdates');
    const recommendationsEl = document.getElementById('recommendations');

    searchBtn.addEventListener('click', handleSearch);
    cityInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSearch();
    });
    interestsInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSearch();
    });

    async function handleSearch() {
        const city = cityInput.value.trim();
        const interests = interestsInput.value.trim();

        if (!city) return;

        // Reset UI
        resultDiv.classList.add('hidden');
        errorDiv.classList.add('hidden');
        loadingDiv.classList.remove('hidden');

        try {
            const response = await fetch('/weather', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ city, interests }),
            });

            if (!response.ok) {
                throw new Error('Failed to fetch weather data');
            }

            const data = await response.json();
            updateUI(city, data);
        } catch (error) {
            console.error('Error:', error);
            errorMessage.textContent = 'Could not retrieve data. Please try again.';
            errorDiv.classList.remove('hidden');
        } finally {
            loadingDiv.classList.add('hidden');
        }
    }

    function updateUI(city, data) {
        cityNameEl.textContent = city;
        temperatureEl.textContent = data.temperature;
        weatherConditionEl.textContent = data.weather;
        aqiEl.textContent = data.aqi;
        tomorrowForecastEl.textContent = data.tomorrow_forecast;

        // Handle potentially missing fields gracefully
        cityUpdatesEl.textContent = data.city_updates || "No updates available.";

        // Format recommendations if it's a list (though API returns string usually, let's be safe)
        if (Array.isArray(data.recommendations)) {
            recommendationsEl.innerHTML = data.recommendations.map(item => `• ${item}`).join('<br>');
        } else {
            recommendationsEl.textContent = data.recommendations || "No recommendations available.";
        }

        resultDiv.classList.remove('hidden');
    }
});
