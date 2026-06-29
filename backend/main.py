from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from backend.services.stock_service import get_stock_history
from backend.services.ai_service import forecast_stock
from backend.services.llm_service import generate_financial_analysis
import uvicorn

import os
from dotenv import load_dotenv

# Load environment variables from .env file (checks project root/cwd)
load_dotenv()

# DeepSeek API Key Configuration
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', 'YOUR_DEEPSEEK_API_KEY_HERE')

app = FastAPI(
    title="Stock Predictor API",
    description="FastAPI Backend for retrieving historical stock data and generating mock forecasts",
    version="1.0.0"
)

# Configure CORS to allow communication from Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins, adjust in production for specific domains
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all HTTP headers
)

@app.get("/")
def read_root():
    return {"status": "healthy", "message": "Welcome to the Stock Predictor API. Use /api/forecast/{ticker} to get stock data."}

@app.get("/api/forecast/{ticker}", status_code=status.HTTP_200_OK)
async def get_forecast(ticker: str):
    """
    Retrieves historical stock data for the last 6 months and generates a 7-day forecast.

    Args:
        ticker (str): The stock symbol (e.g. 'THYAO.IS', 'AAPL')

    Returns:
        dict: A JSON object containing:
            - ticker: The stock ticker (uppercased)
            - historical: List of date-close historical data
            - forecast: List of date-close forecasted data
            - current_price: Float
            - target_price: Float
            - signal: String
            - ai_analysis: String
    """
    ticker_upper = ticker.upper().strip()
    if not ticker_upper:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticker symbol cannot be empty."
        )

    try:
        # 1. Fetch 6 months historical close prices
        historical_data = get_stock_history(ticker_upper)
        
        if not historical_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No data could be retrieved for ticker '{ticker_upper}'. Please check if the ticker code is correct."
            )
            
        # 2. Generate 7 days simulated forecast based on historical data
        forecast_data = forecast_stock(historical_data, forecast_days=7)
        
        # 3. Calculate current price, target price and signal
        current_price = historical_data[-1]["close"]
        target_price = forecast_data[-1]["close"]
        
        # Sinyal Hesaplama: %2 eşik değeri (threshold)
        pct_change = (target_price - current_price) / current_price
        if pct_change >= 0.02:
            signal = "AL"
        elif pct_change <= -0.02:
            signal = "SAT"
        else:
            signal = "TUT"
            
        # 4. Extract covariates from the last historical point
        last_point = historical_data[-1]
        covariates_summary = {k: v for k, v in last_point.items() if k not in ['date', 'close']}
        
        # 5. Call DeepSeek LLM service to generate financial commentary
        ai_analysis = await generate_financial_analysis(
            ticker=ticker_upper,
            current_price=current_price,
            target_price=target_price,
            signal=signal,
            covariates_summary=covariates_summary,
            api_key=DEEPSEEK_API_KEY
        )
            
        # 6. Return combined clean JSON structure
        return {
            "ticker": ticker_upper,
            "historical": historical_data,
            "forecast": forecast_data,
            "current_price": round(current_price, 2),
            "target_price": round(target_price, 2),
            "signal": signal,
            "ai_analysis": ai_analysis
        }
        
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing the request: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
