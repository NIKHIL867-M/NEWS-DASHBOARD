// dashboard.js

// Infinite scroll variables
let currentPage = 1;
let loading = false;
let noMoreArticles = false;

// Base widgets data
const weatherOptions = [
  "🌤️ Sunny, 25°C NYC",
  "⛈️ Thunderstorms, 21°C Chicago",
  "🌧️ Rainy, 19°C London",
  "☀️ Clear, 28°C Los Angeles",
  "🌨️ Snowy, -2°C Toronto"
];

const stocksOptions = [
  "TSLA 680 ▲1.5%, BTC 30000 ▼3.2%",
  "AAPL 152 ▼0.7%, ETH 2000 ▲2.1%",
  "GOOG 2800 ▲0.3%, BTC 29500 ▼1.2%",
  "AMZN 3300 ▲1.2%, DOGE 0.08 ▲4.6%",
  "META 240 ▼2.4%, BTC 31000 ▲1.9%"
];

const factOptions = [
  "Did you know? The Eiffel Tower can be 15 cm taller during hot days.",
  "A day on Venus is longer than a year on Venus.",
  "Octopuses have three hearts and blue blood.",
  "Bananas are berries, but strawberries are not.",
  "The first computer mouse was made of wood."
];

// Load widgets dynamically with smooth fade-in animation
function loadWidgets() {
  const weatherData = weatherOptions[Math.floor(Math.random() * weatherOptions.length)];
  const stocksData = stocksOptions[Math.floor(Math.random() * stocksOptions.length)];
  const factData = factOptions[Math.floor(Math.random() * factOptions.length)];

  const weather = document.getElementById("weather-result");
  const stocks = document.getElementById("stocks-result");
  const fact = document.getElementById("fact-result");

  weather.textContent = weatherData;
  stocks.textContent = stocksData;
  fact.textContent = factData;

  // Add fade-in animation
  [weather, stocks, fact].forEach(el => {
    el.classList.remove("fade-in");
    void el.offsetWidth; // restart animation
    el.classList.add("fade-in");
  });
}

// Keep widgets updating dynamically every 8 seconds
setInterval(loadWidgets, 8000);

// Initial load
loadWidgets();

// Infinite scroll logic
function loadMoreArticles() {
  if (loading || noMoreArticles) return;
  loading = true;
  currentPage++;
  let params = new URLSearchParams(window.location.search);
  params.set('page', currentPage);
  fetch(`/trending/api/trending?${params.toString()}`)
    .then(res => res.json())
    .then(data => {
      if (!data.articles || data.articles.length === 0) {
        noMoreArticles = true;
        return;
      }
      appendArticles(data.articles);
    })
    .catch(e => console.error("Loading more articles failed", e))
    .finally(() => { loading = false; });
}

function appendArticles(articles) {
  const grid = document.getElementById("articles-grid");
  articles.forEach(article => {
    const card = document.createElement("article");
    card.className = "news-card";
    card.innerHTML = article.type === "video" && article.video ? `
      <div class="media-wrapper">
        <video controls poster="${article.image}">
          <source src="${article.video}">
          Your browser does not support the video tag.
        </video>
      </div>
    ` : `
      <div class="media-wrapper">
        <img src="${article.image}" alt="News image" loading="lazy" />
      </div>
    `;
    const content = document.createElement("div");
    content.className = "card-content";
    content.innerHTML = `
      <h2 class="news-title"><a href="${article.url}" target="_blank" rel="noopener">${article.title}</a></h2>
      <p class="news-summary">${article.caption || ''}</p>
      <div class="meta-info">
        <span class="news-source">${article.user}</span>
        <span class="news-date">${article.pubDate ? article.pubDate.substring(0, 16) : ''}</span>
      </div>
    `;
    card.appendChild(content);
    grid.appendChild(card);
  });
}

// Infinite scroll event
window.addEventListener("scroll", () => {
  if (loading || noMoreArticles) return;
  if (window.innerHeight + window.scrollY >= document.body.offsetHeight - 600) {
    loadMoreArticles();
  }
});

// Search form submit
document.getElementById("search-form").onsubmit = function (e) {
  e.preventDefault(); 
  this.submit();
};
