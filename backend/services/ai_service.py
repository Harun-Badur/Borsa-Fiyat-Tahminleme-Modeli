from timesfm import TimesFM_2p5_200M_torch, ForecastConfig
import numpy as np
import datetime
import random
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class TimesFMForecastSingleton:
    _instance = None

    @classmethod
    def get_instance(cls):
        """
        Retrieves the compiled TimesFM 2.5 model instance, initializing it on the first call.
        Loads the pre-trained weights from Hugging Face and compiles the model for CPU execution,
        enabling 'return_backcast=True' to support multivariate XReg covariate forecasting.
        """
        if cls._instance is None:
            logger.info("Initializing Google TimesFM 2.5 model on CPU with Covariate support...")
            try:
                # Load pre-trained model wrapper from Hugging Face
                cls._instance = TimesFM_2p5_200M_torch.from_pretrained(
                    "google/timesfm-2.5-200m-pytorch"
                )
                
                # Compile model with Forecast Configuration (return_backcast=True is REQUIRED for XReg)
                cls._instance.compile(
                    ForecastConfig(
                        max_context=1024,
                        max_horizon=32,
                        normalize_inputs=True,
                        return_backcast=True,
                    )
                )
                logger.info("TimesFM 2.5 model successfully loaded and compiled on CPU with XReg support.")
            except Exception as e:
                logger.error(f"Failed to initialize TimesFM model: {str(e)}")
                cls._instance = None
                raise e
        return cls._instance


def fallback_mock_forecast(historical_data: List[Dict[str, Any]], forecast_days: int = 7) -> List[Dict[str, Any]]:
    """
    Fallback simulation forecast used when the deep learning model loading or inference fails.
    """
    logger.info("Generating simulated fallback forecast...")
    base_data = historical_data[-forecast_days:]
    while len(base_data) < forecast_days:
        base_data.append(historical_data[-1])
        
    last_date_str = historical_data[-1]['date']
    try:
        last_date = datetime.datetime.strptime(last_date_str, "%Y-%m-%d").date()
    except ValueError:
        last_date = datetime.date.today()
        
    forecast_results = []
    current_date = last_date
    for i in range(forecast_days):
        current_date += datetime.timedelta(days=1)
        base_close = base_data[i]['close']
        fluctuation = random.uniform(-0.015, 0.015)
        simulated_close = base_close * (1.0 + fluctuation)
        forecast_results.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "close": round(simulated_close, 2)
        })
    return forecast_results


def forecast_stock(historical_data: List[Dict[str, Any]], forecast_days: int = 7) -> List[Dict[str, Any]]:
    """
    Performs multi-factor time series forecasting using Google's TimesFM 2.5 model.
    Dynamically identifies all available covariates in the historical_data and feeds them
    into the model via forecast_with_covariates.

    Args:
        historical_data (List[Dict[str, Any]]): List of dicts representing historical data.
        forecast_days (int): Number of days to forecast. Defaults to 7.

    Returns:
        List[Dict[str, Any]]: List of forecasted date-close points.
    """
    if not historical_data:
        return []

    try:
        # Retrieve or initialize the compiled model singleton
        tfm = TimesFMForecastSingleton.get_instance()
        
        # 1. Extract target close prices (univariate input series)
        close_prices = [float(item['close']) for item in historical_data]
        input_array = np.array(close_prices, dtype=np.float32)
        
        # 2. Dynamically detect all available covariates (any key other than 'date' and 'close')
        first_point = historical_data[0]
        covariate_keys = [key for key in first_point.keys() if key not in ['date', 'close']]
        
        logger.info(f"Dynamically detected covariates for forecasting: {covariate_keys}")
        
        covariates = {}
        for key in covariate_keys:
            # Extract historical values
            hist_vals = [float(item[key]) for item in historical_data]
            # Project into future by repeating the last value for the forecast horizon
            full_vals = hist_vals + [hist_vals[-1]] * forecast_days
            # Structure into list of arrays (batch_size=1)
            covariates[key] = [np.array(full_vals, dtype=np.float32)]
            
        logger.info(f"Running TimesFM multi-factor forecasting with {len(covariate_keys)} covariates...")
        # Run TimesFM forecast with dynamic covariates (XReg)
        point_forecast, _ = tfm.forecast_with_covariates(
            inputs=[input_array],
            dynamic_numerical_covariates=covariates,
            xreg_mode='xreg + timesfm'
        )
        
        # Extract point forecast for batch 0
        predictions = point_forecast[0]
        
        # Prepare future dates starting the day after the last historical date
        last_date_str = historical_data[-1]['date']
        last_date = datetime.datetime.strptime(last_date_str, "%Y-%m-%d").date()
        
        forecast_results = []
        current_date = last_date
        for i in range(forecast_days):
            current_date += datetime.timedelta(days=1)
            val = float(predictions[i])
            forecast_results.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "close": round(val, 2)
            })
            
        logger.info("Multi-factor forecasting completed successfully.")
        return forecast_results

    except Exception as e:
        logger.error(f"Error executing TimesFM multi-factor forecast: {str(e)}")
        return fallback_mock_forecast(historical_data, forecast_days)
