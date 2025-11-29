// -----------------------
// Sensor Prediction
// -----------------------
document.getElementById("predictBtn").addEventListener("click", async () => {
    const tempInput = document.getElementById("temperature");
    const humidityInput = document.getElementById("humidity");
    const soilInput = document.getElementById("soil");
    const loading = document.getElementById("sensorLoading");
    const output = document.getElementById("output");
    const btn = document.getElementById("predictBtn");

    // Validation
    if (!tempInput.value || !humidityInput.value || !soilInput.value) {
        output.textContent = "⚠️ Please fill in all sensor values";
        output.style.color = "#dc3545";
        return;
    }

    const payload = {
        temperature: Number(tempInput.value),
        humidity: Number(humidityInput.value),
        soil_moisture: Number(soilInput.value)
    };

    // Show loading animation
    loading.style.display = "block";
    btn.disabled = true;
    btn.style.opacity = "0.7";
    output.textContent = "";

    try {
        const res = await fetch("http://localhost:8001/api/predict", {
            method: "POST",
            headers: {"Content-Type":"application/json"},
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        // Format the response nicely
        if (data.error) {
            output.innerHTML = `❌ <strong>Error:</strong> ${data.error}`;
            output.style.color = "#dc3545";
        } else {
            let formattedResult = '';
            
            // Check if new comprehensive format or old format
            if (data.best_crop && data.all_crops) {
                // New comprehensive format
                const bestCrop = data.best_crop;
                formattedResult = `🏆 <strong>BEST CROP FOR YOUR CONDITIONS:</strong> ${bestCrop.name.toUpperCase()}

📊 <strong>Current Conditions:</strong>
   🌡️ Temperature: ${data.input_data.temperature}°C
   💧 Humidity: ${data.input_data.humidity}%
   🌱 Soil Moisture: ${data.input_data.soil_moisture}%

🎯 <strong>Predicted Results for ${bestCrop.name}:</strong>
   🌾 Yield: ${bestCrop.data.yield} tons/hectare
   💰 Revenue: ₹${bestCrop.data.revenue.toLocaleString()}
   💸 Production Cost: ₹${bestCrop.data.cost.toLocaleString()}
   💵 Profit: ₹${bestCrop.data.profit.toLocaleString()}
   📈 Profit Margin: ${bestCrop.data.profit_margin}%
   ⭐ Suitability Score: ${bestCrop.data.suitability_score}%`;
                
                // Add recommendations for best crop
                if (bestCrop.data.recommendations.length > 0) {
                    formattedResult += `\r\n\r\n💡 <strong>Optimization Tips:</strong>`;
                    bestCrop.data.recommendations.forEach(rec => {
                        formattedResult += `\r\n• ${rec}`;
                    });
                }
                
                // Add comparison with other crops
                formattedResult += `\r\n\r\n📉 <strong>All Crop Comparison (Real-time Prices):</strong>`;
                Object.entries(data.all_crops).forEach(([crop, cropData]) => {
                    const profitColor = cropData.profit > 0 ? '🟢' : '🔴';
                    const trendIcon = cropData.market_trend === 'up' ? '📈' : cropData.market_trend === 'down' ? '📉' : '➡️';
                    formattedResult += `\r\n${profitColor} ${crop}: ₹${cropData.profit.toLocaleString()} profit (${cropData.suitability_score}% suitable) ${trendIcon} ₹${cropData.current_price_per_ton?.toLocaleString()}/ton`;
                });
                
                formattedResult += `\r\n\r\n🤖 <strong>Analysis by:</strong> ${data.model_used}`;
            } else {
                // Fallback to old format
                formattedResult = `🎯 <strong>Predicted Yield:</strong> ${data.predicted_yield?.toFixed(2) || 'N/A'} tons/hectare

📊 <strong>Input Parameters:</strong>
   🌡️ Temperature: ${data.input_data.temperature}°C
   💧 Humidity: ${data.input_data.humidity}%
   🌱 Soil Moisture: ${data.input_data.soil_moisture}%

✅ <strong>Status:</strong> ${data.status}`;
            }
            
            output.innerHTML = formattedResult.replace(/\r\n/g, '<br>');
            output.style.color = "#28a745";
            
            // Add pulse animation to result
            output.classList.add('pulse');
            setTimeout(() => output.classList.remove('pulse'), 2000);
        }
    } catch (err) {
        output.innerHTML = `🔌 <strong>Connection Error:</strong> Unable to connect to backend server.<br>Please make sure the server is running on port 8000.`;
        output.style.color = "#dc3545";
        console.error(err);
    } finally {
        // Hide loading animation
        loading.style.display = "none";
        btn.disabled = false;
        btn.style.opacity = "1";
    }
});

// -----------------------
// Language Selection
// -----------------------
const stateLanguages = {
    // India
    'andhra-pradesh': ['Telugu', 'English', 'Hindi'],
    'karnataka': ['Kannada', 'Telugu', 'Tamil', 'English', 'Hindi'],
    'maharashtra': ['Marathi', 'Hindi', 'English'],
    'punjab': ['Punjabi', 'Hindi', 'English'],
    'tamil-nadu': ['Tamil', 'English', 'Telugu'],
    'uttar-pradesh': ['Hindi', 'Urdu', 'English'],
    // United States
    'california': ['English', 'Spanish'],
    'texas': ['English', 'Spanish'],
    'iowa': ['English'],
    'nebraska': ['English'],
    // Brazil
    'sao-paulo': ['Portuguese', 'English'],
    'mato-grosso': ['Portuguese', 'English'],
    // China
    'shandong': ['Chinese', 'English'],
    'henan': ['Chinese', 'English'],
    // Australia
    'new-south-wales': ['English'],
    'victoria': ['English'],
    // Argentina
    'buenos-aires': ['Spanish', 'English'],
    'cordoba': ['Spanish', 'English']
};

let selectedLanguage = 'English';

const languageCodes = {
    'English': 'en',
    'Hindi': 'hi',
    'Telugu': 'te',
    'Tamil': 'ta',
    'Bengali': 'bn',
    'Gujarati': 'gu',
    'Marathi': 'mr',
    'Kannada': 'kn',
    'Malayalam': 'ml',
    'Punjabi': 'pa',
    'Odia': 'or',
    'Assamese': 'as',
    'Spanish': 'es',
    'Portuguese': 'pt',
    'Chinese': 'zh',
    'French': 'fr',
    'German': 'de'
};

function translatePage(language) {
    const langCode = languageCodes[language] || 'en';
    const elements = document.querySelectorAll('[data-' + langCode + ']');
    
    elements.forEach(element => {
        const translation = element.getAttribute('data-' + langCode);
        if (translation) {
            element.textContent = translation;
        }
    });
}

function updateLanguages() {
    const stateSelect = document.getElementById('stateSelect');
    const languageSelect = document.getElementById('languageSelect');
    const selectedState = stateSelect.value;
    
    languageSelect.innerHTML = '';
    
    if (selectedState && stateLanguages[selectedState]) {
        languageSelect.disabled = false;
        
        const defaultOption = document.createElement('option');
        defaultOption.value = '';
        defaultOption.textContent = 'Select your language...';
        languageSelect.appendChild(defaultOption);
        
        stateLanguages[selectedState].forEach(language => {
            const option = document.createElement('option');
            option.value = language.toLowerCase();
            option.textContent = language;
            languageSelect.appendChild(option);
        });
    } else {
        languageSelect.disabled = true;
        const defaultOption = document.createElement('option');
        defaultOption.value = '';
        defaultOption.textContent = 'First select your state...';
        languageSelect.appendChild(defaultOption);
    }
}

function setLanguage() {
    const stateSelect = document.getElementById('stateSelect');
    const languageSelect = document.getElementById('languageSelect');
    const statusDiv = document.getElementById('languageStatus');
    
    const selectedState = stateSelect.options[stateSelect.selectedIndex].text;
    const selectedLang = languageSelect.options[languageSelect.selectedIndex].text;
    
    if (!stateSelect.value || !languageSelect.value) {
        statusDiv.innerHTML = '⚠️ Please select both state and language';
        statusDiv.style.color = '#dc3545';
        return;
    }
    
    selectedLanguage = selectedLang;
    
    // Translate the entire page to selected language
    translatePage(selectedLang);
    
    statusDiv.innerHTML = `✅ Language set to <strong>${selectedLang}</strong> for <strong>${selectedState}</strong><br>🌾 All farming information will be provided in ${selectedLang}`;
    statusDiv.style.color = '#28a745';
    
    // Add pulse animation
    statusDiv.classList.add('pulse');
    setTimeout(() => statusDiv.classList.remove('pulse'), 2000);
    
    // Update other sections with language preference
    updateUILanguage(selectedLang);
}

function updateUILanguage(language) {
    // Store language preference
    localStorage.setItem('farmerLanguage', language);
    localStorage.setItem('farmerState', document.getElementById('stateSelect').value);
    
    // You can add more UI updates here based on selected language
    console.log(`UI updated for language: ${language}`);
}

// Load saved language preference on page load
document.addEventListener('DOMContentLoaded', function() {
    const savedLanguage = localStorage.getItem('farmerLanguage');
    const savedState = localStorage.getItem('farmerState');
    
    if (savedState && savedLanguage) {
        document.getElementById('stateSelect').value = savedState;
        updateLanguages();
        setTimeout(() => {
            document.getElementById('languageSelect').value = savedLanguage.toLowerCase();
            setLanguage();
        }, 100);
    }
});

// -----------------------
// Gemini AI
// -----------------------
const aiResponses = {
    'crop rotation': 'Crop rotation helps maintain soil fertility. Rotate between legumes (beans, peas) and cereals (wheat, rice) to naturally fix nitrogen in soil.',
    'irrigation': 'Drip irrigation saves 30-50% water compared to flood irrigation. Best for vegetables and fruit crops.',
    'fertilizer': 'Use organic compost and vermicompost. Apply NPK fertilizers based on soil testing results.',
    'pest control': 'Use neem oil spray for organic pest control. Introduce beneficial insects like ladybugs.',
    'soil health': 'Test soil pH regularly. Add lime for acidic soil, sulfur for alkaline soil. Maintain 6.0-7.0 pH for most crops.',
    'weather': 'Monitor weather forecasts. Plant before monsoon, harvest before extreme weather events.',
    'seeds': 'Use certified seeds from government agencies. Choose drought-resistant varieties for dry regions.',
    'storage': 'Store grains in airtight containers. Use neem leaves to prevent pest infestation.',
    'market': 'Check mandi prices online. Consider direct selling to consumers for better profits.',
    'subsidy': 'Apply for government subsidies through PM-KISAN scheme and state agriculture departments.'
};

function getAIResponse(prompt) {
    const lowerPrompt = prompt.toLowerCase();
    for (const [key, response] of Object.entries(aiResponses)) {
        if (lowerPrompt.includes(key)) {
            return response;
        }
    }
    return 'I can help with crop rotation, irrigation, fertilizers, pest control, soil health, weather planning, seeds, storage, market prices, and government subsidies. Please ask about any of these topics.';
}

async function askGemini() {
    const promptInput = document.getElementById("prompt");
    const result = document.getElementById("result");
    const loading = document.getElementById("aiLoading");
    const prompt = promptInput.value.trim();

    if (!prompt) {
        result.innerHTML = "⚠️ Please enter a question about agriculture";
        result.style.color = "#dc3545";
        return;
    }

    // Show loading animation
    loading.style.display = "block";
    result.textContent = "";

    // Include language context in the prompt
    const languageContext = selectedLanguage !== 'English' ? 
        `Please respond in ${selectedLanguage} language. ` : '';
    const enhancedPrompt = languageContext + prompt + " (Focus on Indian agriculture and farming practices)";

    try {
        const res = await fetch("http://localhost:8001/api/gemini", {
            method: "POST",
            headers: {"Content-Type":"application/json"},
            body: JSON.stringify({prompt: enhancedPrompt})
        });
        const data = await res.json();
        
        if (data.response) {
            result.innerHTML = `🤖 <strong>AI Response:</strong><br><br>${data.response}`;
            result.style.color = "#333";
            
            // Add pulse animation
            result.classList.add('pulse');
            setTimeout(() => result.classList.remove('pulse'), 2000);
        } else {
            result.innerHTML = "❌ No response from AI";
            result.style.color = "#dc3545";
        }
    } catch (err) {
        // Fallback to local AI responses when backend is unavailable
        const fallbackResponse = getAIResponse(prompt);
        result.innerHTML = `🤖 <strong>AI Assistant (Offline Mode):</strong><br><br>${fallbackResponse}<br><br><em>Note: Connect to internet for advanced AI features.</em>`;
        result.style.color = "#667eea";
        
        // Add pulse animation
        result.classList.add('pulse');
        setTimeout(() => result.classList.remove('pulse'), 2000);
        
        console.log('Using fallback AI responses');
    } finally {
        loading.style.display = "none";
    }
}
// -----------------------
// Crop Recommendations
// -----------------------
const cropData = {
    'rice': {
        season: 'Wet season (varies by region)',
        water: 'High water requirement (1500-2000mm)',
        soil: 'Clay loam, pH 5.5-7.0',
        temperature: '20-35°C',
        tips: 'Flooded fields, SRI method for higher yield, proper drainage at harvest'
    },
    'wheat': {
        season: 'Cool season (varies by region)',
        water: 'Moderate water requirement (450-650mm)',
        soil: 'Well-drained loam, pH 6.0-7.5',
        temperature: '15-25°C',
        tips: 'Winter crop in most regions, avoid waterlogging, split nitrogen application'
    },
    'maize': {
        season: 'Warm season (global)',
        water: 'Moderate water requirement (500-800mm)',
        soil: 'Well-drained loam, pH 6.0-7.5',
        temperature: '21-27°C',
        tips: 'Good drainage essential, side-dress with nitrogen, monitor for pests'
    },
    'cotton': {
        season: 'Long warm season',
        water: 'Moderate water requirement (700-1300mm)',
        soil: 'Well-drained soil, pH 6.0-8.0',
        temperature: '21-30°C',
        tips: 'Deep plowing, integrated pest management, harvest in dry conditions'
    },
    'soybean': {
        season: 'Warm season',
        water: 'Moderate water requirement (450-700mm)',
        soil: 'Well-drained soil, pH 6.0-7.0',
        temperature: '20-30°C',
        tips: 'Inoculate with rhizobium bacteria, no nitrogen fertilizer needed'
    },
    'sugarcane': {
        season: 'Year-round (18-24 months)',
        water: 'High water requirement (1500-2500mm)',
        soil: 'Deep fertile soil, pH 6.0-7.5',
        temperature: '20-26°C',
        tips: 'Plant healthy cuttings, regular earthing up, harvest at maturity'
    },
    'barley': {
        season: 'Cool season',
        water: 'Low-moderate requirement (300-500mm)',
        soil: 'Well-drained soil, pH 6.0-7.5',
        temperature: '15-20°C',
        tips: 'Drought tolerant, early planting, good for marginal lands'
    },
    'canola': {
        season: 'Cool season',
        water: 'Moderate water requirement (400-600mm)',
        soil: 'Well-drained soil, pH 6.0-7.5',
        temperature: '12-18°C',
        tips: 'Cool climate crop, early seeding, monitor for blackleg disease'
    },
    'tomato': {
        season: 'Warm season (protected cultivation)',
        water: 'Regular irrigation (400-600mm)',
        soil: 'Well-drained loam, pH 6.0-7.0',
        temperature: '20-25°C',
        tips: 'Transplant seedlings, stake plants, regular pruning and pest control'
    },
    'potato': {
        season: 'Cool season',
        water: 'Regular irrigation (500-700mm)',
        soil: 'Sandy loam, pH 5.2-6.4',
        temperature: '15-20°C',
        tips: 'Plant certified seed tubers, earthing up, harvest before heat stress'
    }
};

async function getCropRecommendations() {
    const cropSelect = document.getElementById('cropSelect');
    const loading = document.getElementById('cropLoading');
    const result = document.getElementById('cropResult');
    
    const selectedCrop = cropSelect.value;
    
    if (!selectedCrop) {
        result.innerHTML = '⚠️ Please select a crop type';
        result.style.color = '#dc3545';
        return;
    }
    
    // Show loading
    loading.style.display = 'block';
    result.textContent = '';
    
    try {
        // Try to get recommendations from backend
        const res = await fetch(`http://localhost:8000/api/crop-recommendations`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({crop: selectedCrop})
        });
        
        if (res.ok) {
            const data = await res.json();
            result.innerHTML = `🌾 <strong>Backend Recommendations:</strong><br><br>${data.recommendations}`;
        } else {
            throw new Error('Backend not available');
        }
    } catch (err) {
        // Fallback to local crop data
        const crop = cropData[selectedCrop];
        if (crop) {
            const recommendations = `🌾 <strong>${selectedCrop.toUpperCase()} Cultivation Guide:</strong><br><br>
            📅 <strong>Season:</strong> ${crop.season}<br>
            💧 <strong>Water Needs:</strong> ${crop.water}<br>
            🌱 <strong>Soil Requirements:</strong> ${crop.soil}<br>
            🌡️ <strong>Temperature:</strong> ${crop.temperature}<br><br>
            💡 <strong>Expert Tips:</strong><br>${crop.tips}`;
            
            result.innerHTML = recommendations;
        } else {
            result.innerHTML = '❌ Crop data not available';
        }
    }
    
    result.style.color = '#28a745';
    result.classList.add('pulse');
    setTimeout(() => result.classList.remove('pulse'), 2000);
    
    loading.style.display = 'none';
}

// -----------------------
// Market Prices
// -----------------------
async function getMarketPrices() {
    const loading = document.getElementById('marketLoading');
    const result = document.getElementById('marketResult');
    
    loading.style.display = 'block';
    result.textContent = '';
    
    try {
        const res = await fetch('http://localhost:8000/api/market-prices');
        const data = await res.json();
        
        let pricesHTML = `📈 <strong>Current Market Prices</strong><br>
        🕰️ <em>Last Updated: ${data.last_updated}</em><br>
        🏢 <em>Source: ${data.source}</em><br><br>`;
        
        Object.entries(data.prices).forEach(([crop, priceData]) => {
            const trendIcon = priceData.trend === 'up' ? '📈' : 
                             priceData.trend === 'down' ? '📉' : '➡️';
            const changeColor = priceData.change_percent.startsWith('+') ? 'green' : 
                               priceData.change_percent.startsWith('-') ? 'red' : 'blue';
            
            pricesHTML += `🌾 <strong>${crop.toUpperCase()}:</strong> ₹${priceData.price_per_quintal}/quintal ${trendIcon}<br>
                <span style="color: ${changeColor}">${priceData.change_percent}</span> | ${priceData.market}<br><br>`;
        });
        
        result.innerHTML = pricesHTML;
        result.style.color = '#28a745';
        
    } catch (err) {
        // Fallback prices
        const fallbackPrices = `📈 <strong>Market Prices (Offline Data)</strong><br><br>
        🌾 <strong>RICE:</strong> ₹2,850/quintal 📈 +2.3%<br>
        🌾 <strong>WHEAT:</strong> ₹2,200/quintal 📈 +1.8%<br>
        🌾 <strong>COTTON:</strong> ₹5,800/quintal 📉 -0.5%<br>
        🌾 <strong>MAIZE:</strong> ₹1,950/quintal 📈 +3.1%<br>
        🌾 <strong>SUGARCANE:</strong> ₹380/quintal 📈 +1.2%<br>
        🌾 <strong>SOYBEAN:</strong> ₹4,200/quintal 📈 +2.7%<br>
        🌾 <strong>TOMATO:</strong> ₹1,800/quintal 📉 -5.2%<br>
        🌾 <strong>POTATO:</strong> ₹1,200/quintal ➡️ +0.8%<br><br>
        <em>Note: Connect to internet for live prices</em>`;
        
        result.innerHTML = fallbackPrices;
        result.style.color = '#667eea';
    }
    
    result.classList.add('pulse');
    setTimeout(() => result.classList.remove('pulse'), 2000);
    loading.style.display = 'none';
}

// Auto-load market prices on page load
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(getMarketPrices, 1000);
});

function askQuickQuestion(question) {
    document.getElementById('prompt').value = question;
    askGemini();
}

// Add event listener for Enter key on prompt input
document.getElementById("prompt").addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        askGemini();
    }
});

// Add input validation and visual feedback
document.addEventListener('DOMContentLoaded', function() {
    const inputs = document.querySelectorAll('input[type="number"]');
    
    inputs.forEach(input => {
        input.addEventListener('input', function() {
            const value = parseFloat(this.value);
            const min = parseFloat(this.min);
            const max = parseFloat(this.max);
            
            if (value < min || value > max) {
                this.style.borderColor = '#dc3545';
                this.style.boxShadow = '0 0 0 3px rgba(220, 53, 69, 0.1)';
            } else {
                this.style.borderColor = '#28a745';
                this.style.boxShadow = '0 0 0 3px rgba(40, 167, 69, 0.1)';
            }
        });
        
        input.addEventListener('blur', function() {
            this.style.borderColor = '#e1e5e9';
            this.style.boxShadow = 'none';
        });
    });
    
    // Add floating animation to particles
    const particles = document.querySelectorAll('.particle');
    particles.forEach((particle, index) => {
        particle.style.animationDelay = `${index * 0.5}s`;
        particle.style.top = `${Math.random() * 100}%`;
    });
});