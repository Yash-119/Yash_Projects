function findMarkets() {
    const location = document.getElementById("location").value.trim().toLowerCase();
    const bigMarkets = [
        "mahatma phule mandai, pune",
        "shri chhatrapati shivaji market yard, pune",
        "byculla vegetable market, mumbai",
        "crawford market (mahatma jyotiba phule mandai), mumbai",
        "nagpur apmc market, kalamna",
        "cotton market, nagpur",
        "sarafa bazaar, nagpur",
        "gulmandi, aurangabad",
        "connaught shopping market, aurangabad",
        "lonand market yard",
        "satara mega food park, satara",
        "laxmi road market, pune"
    ];
    const localMarkets = [
        "munawwar ayyaj bagwan, karad",
        "fresh market, karad",
        "agricultural produce market committee (apmc), karad",
        "panchgani market, panchgani",
        "wai local market, wai",
        "satara local market, satara",
        "shivaji nagar market, karad"
    ];

    let foundMarkets = [];

    if (location) {
        // Search big markets
        foundMarkets = bigMarkets.filter(market => market.includes(location));
        if (foundMarkets.length === 0) {
            // If not found in big markets, search in local markets
            foundMarkets = localMarkets.filter(market => market.includes(location));
        }
    }

    displayResults(foundMarkets);
}

function displayResults(foundMarkets) {
    const bigMarketsList = document.getElementById("big-markets");
    const localMarketsList = document.getElementById("local-markets");
    bigMarketsList.innerHTML = '';
    localMarketsList.innerHTML = '';

    if (foundMarkets.length === 0) {
        alert('No markets found for the entered location.');
        return;
    }

    foundMarkets.forEach(market => {
        const li = document.createElement('li');
        li.textContent = market;
        if (bigMarkets.includes(market.toLowerCase())) {
            bigMarketsList.appendChild(li);
        } else {
            localMarketsList.appendChild(li);
        }
    });
}

// Map Initialization (Optional, using Google Maps API or Leaflet)
function initMap() {
    const map = new google.maps.Map(document.getElementById("map"), {
        center: { lat: 18.5204, lng: 73.8567 }, // Centered on Pune (You can adjust coordinates)
        zoom: 10,
    });

    // Example: Adding a marker for Pune
    new google.maps.Marker({
        position: { lat: 18.5204, lng: 73.8567 },
        map: map,
        title: "Pune",
    });
}

// You can use Google Maps API to add more markers based on market locations
