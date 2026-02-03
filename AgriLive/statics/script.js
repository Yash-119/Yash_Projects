document.addEventListener("DOMContentLoaded", function () {
    fetch("data.json")
        .then(response => response.json())
        .then(data => {
            let tableBody = document.getElementById("market-data");
            if (tableBody) {
                loadTable(data.crops);
            }
        });
});

function loadTable(crops) {
    let tableBody = document.getElementById("market-data");
    tableBody.innerHTML = "";
    crops.forEach(crop => {
        let row = `<tr><td>${crop.name}</td><td>₹ ${crop.price.toLocaleString()}</td></tr>`;
        tableBody.innerHTML += row;
    });
}

function searchCrops() {
    let searchValue = document.getElementById("searchBar").value.toLowerCase();
    fetch("data.json")
        .then(response => response.json())
        .then(data => {
            let filteredCrops = data.crops.filter(crop => crop.name.toLowerCase().includes(searchValue));
            loadTable(filteredCrops);
        });
}
