import httpx
import logging

logger = logging.getLogger(__name__)

async def generate_financial_analysis(
    ticker: str, 
    current_price: float, 
    target_price: float, 
    signal: str, 
    covariates_summary: dict,
    api_key: str
) -> str:
    """
    Generates a Wall Street-style quantitative explanation of the forecast using DeepSeek LLM.
    Handles fallbacks gracefully if the API key is not set or requests fail.

    Args:
        ticker (str): The stock ticker (e.g. 'THYAO.IS', 'AAPL')
        current_price (float): The current closing price.
        target_price (float): The 7-day forecasted target price.
        signal (str): The calculated signal ('AL', 'SAT', 'TUT').
        covariates_summary (dict): The last known values of macro and sector indicators.
        api_key (str): The DeepSeek API Key.

    Returns:
        str: A clean, corporate 3-4 sentence Turkish paragraph.
    """
    fallback_message = "Finansal analiz raporu şu anda oluşturulamıyor. Lütfen API anahtarınızı kontrol edin veya daha sonra tekrar deneyiniz."

    # Validate API key
    if not api_key or api_key == "YOUR_DEEPSEEK_API_KEY_HERE" or api_key.strip() == "":
        logger.warning("DeepSeek API key is not configured. Returning fallback report.")
        return fallback_message

    # Format covariates details for prompt
    cov_str = ", ".join([f"{k.upper()}: {v:.2f}" for k, v in covariates_summary.items()])

    # Construct the user prompt
    prompt = (
        f"Aşağıdaki verileri analiz et:\n"
        f"- Hisse Senedi: {ticker}\n"
        f"- Mevcut Fiyat: {current_price}\n"
        f"- 7 Gün Sonraki Hedef: {target_price}\n"
        f"- Yapay Zeka Sinyali: {signal}\n"
        f"- Makro ve Sektörel Dışsal Değişken Değerleri: {cov_str}\n\n"
        f"Lütfen TimesFM zaman serisi modelinin bu hisse için neden '{signal}' sinyali verdiğini, "
        f"yukarıdaki dışsal makro/sektörel faktörlerin korelasyonlarını göz önünde bulundurarak finansal mantıkla açıkla. "
        f"Açıklama kurumsal, Wall Street analisti tonunda, doğrudan sonuca odaklı ve maksimum 3-4 cümleden oluşan tek bir Türkçe paragraf olmalıdır."
    )

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Sen kıdemli bir Wall Street kantitatif analistisin. Çok değişkenli TimesFM yapay zeka "
                            "modelinin ürettiği sinyalleri ve makro/sektörel dışsal faktörlerin (Dolar, VIX, Petrol "
                            "veya Çip endeksleri) korelasyonunu finansal mantıkla açıklayan bir uzmansın."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 300,
                "temperature": 0.3
            }
            
            logger.info(f"Sending analysis request to DeepSeek for {ticker}...")
            response = await client.post("https://api.deepseek.com/v1/chat/completions", json=payload, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                analysis = result['choices'][0]['message']['content'].strip()
                logger.info(f"Successfully generated analysis for {ticker}.")
                return analysis
            else:
                logger.error(f"DeepSeek API error (Status {response.status_code}): {response.text}")
                return fallback_message
                
    except Exception as e:
        logger.error(f"Failed to query DeepSeek API: {str(e)}")
        return fallback_message
