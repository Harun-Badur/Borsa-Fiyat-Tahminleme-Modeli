import yfinance as yf
import pandas as pd
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Expert sector mapping dictionary
SECTOR_COVARIATES = {
    # Havacılık sektörü için maliyet kırılımı: Brent Petrol
    "THYAO.IS": ["BZ=F"],
    "PGSUS.IS": ["BZ=F"],
    # Teknoloji ve Çip bağımlılığı için: Küresel Yarı İletken Endeksi (SOXX)
    "AAPL": ["SOXX"],
    "ASELS.IS": ["SOXX"],
    # Elektrikli Araç ve Batarya Teknolojileri için: Küresel Lityum Endeksi (LIT)
    "TSLA": ["LIT"],
    "FROTO.IS": ["LIT"],
    # Demir-Çelik ve Ağır Sanayi için: Metaller ve Madencilik Endeksi (XME)
    "EREGL.IS": ["XME"],
    "KRDMD.IS": ["XME"]
}

# Standard macro indices always included
MACRO_TICKERS = {
    "XU100.IS": "xu100",
    "USDTRY=X": "usdtry",
    "^VIX": "vix"
}

def normalize_key_name(ticker: str) -> str:
    """
    Normalizes stock symbols into clean lowercase variable names.
    e.g., 'BZ=F' -> 'bz_f', '^VIX' -> 'vix', 'XU100.IS' -> 'xu100', 'USDTRY=X' -> 'usdtry'
    """
    name = ticker.lower().strip()
    if name.startswith('^'):
        name = name[1:]
    name = name.replace('.is', '').replace('=x', '').replace('=', '_').replace('-', '_')
    return name

def clean_and_format_df(df: pd.DataFrame, col_name: str) -> pd.DataFrame:
    """
    Resets index, extracts timezone-naive date string 'YYYY-MM-DD',
    and returns a clean DataFrame with ['date', col_name] columns.
    """
    if df.empty:
        return pd.DataFrame(columns=['date', col_name])
    
    df = df.copy()
    df.reset_index(inplace=True)
    
    # Locate date/time column
    date_col = None
    for col in df.columns:
        if 'date' in col.lower():
            date_col = col
            break
            
    if not date_col:
        df['date'] = df.index
        date_col = 'date'
        
    df['date_str'] = pd.to_datetime(df[date_col]).dt.strftime('%Y-%m-%d')
    return df[['date_str', 'Close']].rename(columns={'date_str': 'date', 'Close': col_name})

def get_stock_history(ticker: str) -> List[Dict[str, Any]]:
    """
    Fetches 6 months of daily close data for the target stock and merges it
    with standard macro variables (BIST 100, USD/TRY, VIX) and sector-specific indicators
    if defined in SECTOR_COVARIATES.

    Args:
        ticker (str): Target stock symbol (e.g. 'THYAO.IS', 'AAPL')

    Returns:
        List[Dict[str, Any]]: List of data points containing:
                              'date', 'close', and dynamic keys for macro/sector indicators.
    """
    ticker_upper = ticker.upper().strip()
    try:
        logger.info(f"Downloading 6 months historical data for target stock: {ticker_upper}")
        stock = yf.Ticker(ticker_upper)
        df_stock_raw = stock.history(period="6mo")
        if df_stock_raw.empty:
            logger.warning(f"Target stock data empty for: {ticker_upper}")
            return []
            
        df_stock = clean_and_format_df(df_stock_raw, 'close')
        merged_df = df_stock.copy()
        
        # 1. Download and merge standard macro indices
        for macro_ticker, clean_name in MACRO_TICKERS.items():
            try:
                raw_df = yf.Ticker(macro_ticker).history(period="6mo")
                clean_df = clean_and_format_df(raw_df, clean_name)
                merged_df = merged_df.merge(clean_df, on='date', how='left')
            except Exception as ex:
                logger.warning(f"Could not download macro index {macro_ticker}: {str(ex)}")
                merged_df[clean_name] = pd.NA
                
        # 2. Check and download sector-specific indicators
        sector_tickers = SECTOR_COVARIATES.get(ticker_upper, [])
        for sector_ticker in sector_tickers:
            clean_name = normalize_key_name(sector_ticker)
            try:
                logger.info(f"Dynamically loading sector indicator: {sector_ticker} -> {clean_name}")
                raw_df = yf.Ticker(sector_ticker).history(period="6mo")
                clean_df = clean_and_format_df(raw_df, clean_name)
                merged_df = merged_df.merge(clean_df, on='date', how='left')
            except Exception as ex:
                logger.warning(f"Could not download sector indicator {sector_ticker}: {str(ex)}")
                merged_df[clean_name] = pd.NA
                
        # 3. Fill missing values (due to holidays, weekend gaps, and market offsets)
        # Using forward-fill (ffill), then backward-fill (bfill)
        covariate_cols = [col for col in merged_df.columns if col not in ['date', 'close']]
        for col in covariate_cols:
            merged_df[col] = merged_df[col].ffill().bfill()
            
            # Setup safe default value in case of total download failure
            if merged_df[col].isna().all():
                if 'usdtry' in col:
                    merged_df[col] = 32.0
                elif 'vix' in col:
                    merged_df[col] = 15.0
                elif 'xu100' in col:
                    merged_df[col] = 10000.0
                else:
                    # Generic default for sector indicators
                    merged_df[col] = 100.0
                    
        # 4. Build final structured list of dicts
        result = []
        for _, row in merged_df.iterrows():
            close_val = row['close']
            if pd.isna(close_val):
                continue
            
            row_dict = {
                "date": row['date'],
                "close": float(close_val)
            }
            # Dynamically append all covariates present in the row
            for col in covariate_cols:
                row_dict[col] = float(row[col])
                
            result.append(row_dict)
            
        logger.info(f"Successfully processed {len(result)} merged multi-factor data points for {ticker_upper}.")
        return result

    except Exception as e:
        logger.error(f"Error in stock history service for {ticker_upper}: {str(e)}")
        raise e
