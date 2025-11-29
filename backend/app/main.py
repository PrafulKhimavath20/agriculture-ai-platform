import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# optional Google Generative AI (Gemini) support
try:
    import google.generativeai as genai
    _GENAI_AVAILABLE = True
except Exception:
    genai = None
    _GENAI_AVAILABLE = False

from app.api.v1 import router as v1
from app import models, utils
from app.database import engine
from pydantic import BaseModel


# load environment variables
load_dotenv()

# configure model if available and API key present
_GEMINI_KEY = os.getenv("GEMINI_API_KEY")
model = None
if _GENAI_AVAILABLE and _GEMINI_KEY:
    try:
        genai.configure(api_key=_GEMINI_KEY)
        model = genai.GenerativeModel("gemini-pro")
    except Exception:
        model = None


app = FastAPI(title='AIML International Agriculture')
app.include_router(v1)

# Sensor data model for frontend
class SensorData(BaseModel):
    temperature: float
    humidity: float
    soil_moisture: float

# CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event('startup')
async def startup():
	# create tables
	async with engine.begin() as conn:
		await conn.run_sync(models.Base.metadata.create_all)


@app.get('/')
def read_root():
	return {'status': 'ok', 'service': 'AIML-International-Agriculture'}

def get_current_market_prices() -> dict:
    """Get current market prices (in practice, fetch from API)"""
    return {
        'rice': 28500, 'wheat': 22000, 'cotton': 58000, 
        'maize': 19500, 'sugarcane': 3800, 'soybean': 42000,
        'tomato': 18000, 'potato': 12000
    }

def calculate_comprehensive_analysis(temp: float, humidity: float, soil_moisture: float) -> dict:
    """Comprehensive analysis with yield, profit, and optimization recommendations"""
    # Get current market prices
    current_prices = get_current_market_prices()
    
    # Optimal ranges for different crops
    crop_optima = {
        'rice': {'temp': 28, 'humidity': 80, 'soil': 60, 'base_yield': 5.5},
        'wheat': {'temp': 20, 'humidity': 50, 'soil': 45, 'base_yield': 4.2},
        'cotton': {'temp': 27, 'humidity': 60, 'soil': 50, 'base_yield': 2.8},
        'maize': {'temp': 25, 'humidity': 65, 'soil': 55, 'base_yield': 6.0},
        'sugarcane': {'temp': 26, 'humidity': 75, 'soil': 65, 'base_yield': 70},
        'soybean': {'temp': 24, 'humidity': 70, 'soil': 50, 'base_yield': 3.2},
        'tomato': {'temp': 22, 'humidity': 65, 'soil': 55, 'base_yield': 45},
        'potato': {'temp': 18, 'humidity': 60, 'soil': 50, 'base_yield': 25}
    }
    
    results = {}
    
    for crop, optima in crop_optima.items():
        # Calculate factors
        temp_factor = max(0.2, 1 - abs(temp - optima['temp']) / 15)
        humidity_factor = max(0.2, 1 - abs(humidity - optima['humidity']) / 30)
        soil_factor = max(0.2, 1 - abs(soil_moisture - optima['soil']) / 25)
        
        # Calculate yield
        yield_per_hectare = optima['base_yield'] * temp_factor * humidity_factor * soil_factor
        
        # Calculate profit (assuming 1 hectare, basic costs)
        production_cost = {
            'rice': 35000, 'wheat': 25000, 'cotton': 40000, 
            'maize': 30000, 'sugarcane': 80000, 'soybean': 28000,
            'tomato': 60000, 'potato': 45000
        }
        
        # Use current market prices
        price_per_ton = current_prices.get(crop, 20000)
        revenue = yield_per_hectare * price_per_ton
        cost = production_cost[crop]
        profit = revenue - cost
        profit_margin = (profit / revenue * 100) if revenue > 0 else 0
        
        # Generate optimization recommendations
        recommendations = []
        if abs(temp - optima['temp']) > 3:
            if temp > optima['temp']:
                recommendations.append(f"🌡️ Temperature {temp}°C is high. Use shade nets or mulching")
            else:
                recommendations.append(f"🌡️ Temperature {temp}°C is low. Consider greenhouse cultivation")
        
        if abs(humidity - optima['humidity']) > 10:
            if humidity > optima['humidity']:
                recommendations.append(f"💧 Humidity {humidity}% is high. Improve ventilation")
            else:
                recommendations.append(f"💧 Humidity {humidity}% is low. Use misting systems")
        
        if abs(soil_moisture - optima['soil']) > 8:
            if soil_moisture > optima['soil']:
                recommendations.append(f"🌱 Soil moisture {soil_moisture}% is high. Improve drainage")
            else:
                recommendations.append(f"🌱 Soil moisture {soil_moisture}% is low. Increase irrigation")
        
        results[crop] = {
            'yield': round(yield_per_hectare, 2),
            'revenue': round(revenue, 0),
            'cost': cost,
            'profit': round(profit, 0),
            'profit_margin': round(profit_margin, 1),
            'recommendations': recommendations,
            'suitability_score': round((temp_factor + humidity_factor + soil_factor) / 3 * 100, 1),
            'current_price_per_ton': price_per_ton,
            'market_trend': 'up' if crop in ['rice', 'wheat', 'maize', 'soybean'] else 'stable'
        }
    
    return results

# Enhanced sensor prediction endpoint
@app.post("/api/predict")
async def predict_from_sensors(data: SensorData):
    """Enhanced yield prediction with agricultural insights"""
    try:
        # Try ML model first
        ml_model = utils.load_model()
        if ml_model:
            features = [data.temperature, data.humidity, data.soil_moisture]
            ml_prediction = float(ml_model.predict([features])[0])
        else:
            ml_prediction = None
        
        # Get comprehensive analysis for all crops
        crop_analysis = calculate_comprehensive_analysis(
            data.temperature, data.humidity, data.soil_moisture
        )
        
        # Find best crop for current conditions
        best_crop = max(crop_analysis.items(), key=lambda x: x[1]['suitability_score'])
        
        # Use ML prediction if available for the best crop
        if ml_prediction:
            crop_analysis[best_crop[0]]['yield'] = ml_prediction
            crop_analysis[best_crop[0]]['revenue'] = ml_prediction * 25000  # Average price
            crop_analysis[best_crop[0]]['profit'] = crop_analysis[best_crop[0]]['revenue'] - crop_analysis[best_crop[0]]['cost']
        
        return {
            "input_data": {
                "temperature": data.temperature,
                "humidity": data.humidity,
                "soil_moisture": data.soil_moisture
            },
            "best_crop": {
                "name": best_crop[0],
                "data": best_crop[1]
            },
            "all_crops": crop_analysis,
            "model_used": "ML Model" if ml_prediction else "Agricultural Algorithm",
            "status": "success"
        }
    except Exception as e:
        return {"error": str(e), "predicted_yield": 0}

# Enhanced AI responses for agriculture
ai_knowledge_base = {
    'crop rotation': 'Crop rotation is essential for soil health. Rotate legumes (beans, peas) with cereals (wheat, rice) to fix nitrogen naturally. Follow a 3-4 year cycle for best results.',
    'irrigation': 'Drip irrigation saves 30-50% water. Best for vegetables and fruits. Sprinkler irrigation works well for cereals. Check soil moisture before watering.',
    'fertilizer': 'Use organic compost first. Apply NPK based on soil test: N for leaves, P for roots, K for fruits. Vermicompost improves soil structure.',
    'pest control': 'Neem oil spray (2ml/liter) for organic control. Introduce beneficial insects like ladybugs. Crop rotation reduces pest buildup.',
    'soil health': 'Maintain pH 6.0-7.0 for most crops. Add lime for acidic soil, sulfur for alkaline. Test soil every 2-3 years. Add organic matter regularly.',
    'weather': 'Monitor 7-day forecasts. Plant before monsoon, harvest before storms. Use weather apps for farming decisions.',
    'seeds': 'Use certified seeds from government agencies. Choose drought-resistant varieties for dry regions. Store seeds in cool, dry places.',
    'storage': 'Store grains in airtight containers. Use neem leaves to prevent insects. Maintain 12-14% moisture content.',
    'market': 'Check mandi prices on eNAM portal. Consider direct selling for 20-30% better prices. Form farmer groups for bulk selling.',
    'subsidy': 'Apply for PM-KISAN (₹6000/year). Check state subsidies for seeds, fertilizers. Use DBT for direct benefit transfer.'
}

def get_enhanced_ai_response(prompt: str) -> str:
    """Get enhanced AI response with agriculture knowledge"""
    prompt_lower = prompt.lower()
    
    # Check for keywords in prompt
    for keyword, response in ai_knowledge_base.items():
        if keyword in prompt_lower:
            return f"🌾 **{keyword.title()} Advice:**\n\n{response}\n\n💡 **Additional Tips:** Always consult local agricultural extension officers for region-specific advice."
    
    # General agriculture response
    return "🌱 **Agriculture Assistant:** I can help with crop rotation, irrigation, fertilizers, pest control, soil health, weather planning, seeds, storage, market prices, and government subsidies. Please ask about any specific farming topic!"

# Gemini AI endpoint with fallback
@app.post("/api/gemini")
async def gemini_ai(data: dict):
    """Enhanced AI endpoint with fallback responses"""
    user_prompt = data.get("prompt", "")
    
    # Try Gemini first if available
    if model is not None:
        try:
            response = model.generate_content(user_prompt + " (Focus on Indian agriculture and practical farming advice)")
            return {"response": getattr(response, 'text', str(response))}
        except Exception:
            pass  # Fall back to local responses
    
    # Fallback to enhanced local responses
    enhanced_response = get_enhanced_ai_response(user_prompt)
    return {"response": enhanced_response}

# Crop recommendations endpoint
@app.post("/api/crop-recommendations")
async def get_crop_recommendations(data: dict):
    """Get detailed crop cultivation recommendations"""
    crop = data.get("crop", "").lower()
    
    crop_recommendations = {
        'rice': "🌾 **Rice Cultivation Guide:**\n\n📅 **Season:** Kharif (June-October)\n💧 **Water:** High requirement (1500-2000mm)\n🌱 **Soil:** Clay loam, pH 5.5-7.0\n🌡️ **Temperature:** 20-35°C\n\n💡 **Expert Tips:**\n• Use System of Rice Intensification (SRI) for 20-30% higher yield\n• Maintain 2-3cm water level during vegetative stage\n• Apply organic matter before transplanting\n• Use certified seeds and treat with fungicide",
        'wheat': "🌾 **Wheat Cultivation Guide:**\n\n📅 **Season:** Rabi (November-April)\n💧 **Water:** Moderate requirement (450-650mm)\n🌱 **Soil:** Well-drained loam, pH 6.0-7.5\n🌡️ **Temperature:** 15-25°C\n\n💡 **Expert Tips:**\n• Sow after soil temperature drops below 20°C\n• Apply nitrogen in 3 split doses\n• Ensure proper drainage to prevent waterlogging\n• Harvest when moisture content is 20-25%",
        'cotton': "🌾 **Cotton Cultivation Guide:**\n\n📅 **Season:** Kharif (April-October)\n💧 **Water:** Moderate requirement (700-1300mm)\n🌱 **Soil:** Black cotton soil, pH 6.0-8.0\n🌡️ **Temperature:** 21-30°C\n\n💡 **Expert Tips:**\n• Deep plowing (20-25cm) for better root development\n• Use Bt cotton varieties for pest resistance\n• Implement Integrated Pest Management (IPM)\n• Pick cotton in dry weather to maintain quality"
    }
    
    if crop in crop_recommendations:
        return {"recommendations": crop_recommendations[crop]}
    else:
        return {"recommendations": "🌱 **General Crop Advice:**\n\nFor successful cultivation:\n• Test soil before planting\n• Use quality seeds from certified sources\n• Follow recommended spacing and depth\n• Implement integrated pest management\n• Monitor weather conditions regularly"}

# Real-time market prices endpoint
@app.get("/api/market-prices")
async def get_market_prices():
    """Get current market prices for major crops in India"""
    # Simulated real-time prices (in practice, fetch from eNAM API or other sources)
    import datetime
    current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    market_prices = {
        "last_updated": current_date,
        "source": "eNAM & Market Intelligence",
        "prices": {
            "rice": {
                "price_per_quintal": 2850,
                "price_per_ton": 28500,
                "change_percent": "+2.3",
                "trend": "up",
                "market": "Delhi Mandi"
            },
            "wheat": {
                "price_per_quintal": 2200,
                "price_per_ton": 22000,
                "change_percent": "+1.8",
                "trend": "up",
                "market": "Punjab Mandi"
            },
            "cotton": {
                "price_per_quintal": 5800,
                "price_per_ton": 58000,
                "change_percent": "-0.5",
                "trend": "down",
                "market": "Gujarat Mandi"
            },
            "maize": {
                "price_per_quintal": 1950,
                "price_per_ton": 19500,
                "change_percent": "+3.1",
                "trend": "up",
                "market": "Karnataka Mandi"
            },
            "sugarcane": {
                "price_per_quintal": 380,
                "price_per_ton": 3800,
                "change_percent": "+1.2",
                "trend": "up",
                "market": "UP Mandi"
            },
            "soybean": {
                "price_per_quintal": 4200,
                "price_per_ton": 42000,
                "change_percent": "+2.7",
                "trend": "up",
                "market": "MP Mandi"
            },
            "tomato": {
                "price_per_quintal": 1800,
                "price_per_ton": 18000,
                "change_percent": "-5.2",
                "trend": "down",
                "market": "Maharashtra Mandi"
            },
            "potato": {
                "price_per_quintal": 1200,
                "price_per_ton": 12000,
                "change_percent": "+0.8",
                "trend": "stable",
                "market": "West Bengal Mandi"
            }
        }
    }
    
    return market_prices
