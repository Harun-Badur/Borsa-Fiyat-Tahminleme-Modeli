# AI-Powered Multi-Factor Financial Forecasting Terminal

An enterprise-grade, real-time financial analytics dashboard combining Google's **TimesFM 2.5** (Time-series Foundation Model) with **DeepSeek-V3** Chat Completions to deliver Explainable AI (XAI) stock forecasts. The system dynamically aligns macro and sector-specific indicators ( Brent Crude, SOXX Semiconductor, Lithium, and Metals indices) using dynamic covariates mapping.

---

## 🚀 Core Features

1. **Multivariate Time-Series Forecasting**: Powered by Google's TimesFM 2.5, utilizing dynamic covariates (macro indicators + sector indicators) to project asset prices 7 trading days into the future.
2. **Dynamic Sector-Specific Covariates**: Automatic mapping of target tickers to their financial cost drivers (e.g., Brent Crude for Aviation, SOXX for Semiconductors) for localized feature scaling.
3. **Explainable AI (XAI) Analytics**: Integrated DeepSeek-V3 model acts as a Wall Street quantitative analyst, generating Turkish rationale reports explaining the connection between TimesFM predictions and exogenous indicators.
4. **Full-Viewport Premium UI**: A Bloomberg-style, locked layout (Single Viewport) featuring live financial metric cards (Current Price, 7-Day Target, AI Signal), custom-scrollable reports, and fully responsive Chart.js visualization.

---

## 📈 Financial Methodology

The system dynamically incorporates both universal macro indicators and sector-specific indicators on trading days using left-joins and forward-fill (`ffill()`) gap cleaning.

| Ticker / Category | Asset Name | Dynamic Covariate | Financial Rationale / Purpose |
| :--- | :--- | :--- | :--- |
| **THYAO.IS** / **PGSUS.IS** | Turkish Airlines / Pegasus | **BZ=F** (Brent Crude Oil) | Primary operational fuel cost index for aviation margins. |
| **AAPL** / **ASELS.IS** | Apple / Aselsan | **SOXX** (PHLX Semiconductor ETF) | Chip supply-chain index, critical for hardware manufacturer margins. |
| **TSLA** / **FROTO.IS** | Tesla / Ford Otosan | **LIT** (Global Lithium ETF) | Battery raw material cost index, driving electric vehicle valuation. |
| **EREGL.IS** / **KRDMD.IS** | Erdemir / Kardemir | **XME** (S&P Metals & Mining ETF) | Global iron-ore, steel, and mineral indices for heavy industrial tracking. |
| **Macro Indicator** | BIST 100 Index | **XU100.IS** | Represents local equity market momentum. |
| **Macro Indicator** | USD / TRY Exchange Rate | **USDTRY=X** | Captures currency fluctuations and FX risk exposure. |
| **Macro Indicator** | CBOE Volatility Index | **^VIX** | Measures global fear, tail risk, and market uncertainty. |

---

## 📂 Architecture Layout

```text
Borsa Fiyat Tahmini/
├── backend/
│   ├── services/
│   │   ├── ai_service.py       # TimesFM 2.5 inference engine with dynamic covariates padding
│   │   ├── stock_service.py    # Multi-factor yfinance merger with ffill().bfill() cleanup
│   │   └── llm_service.py      # Async DeepSeek Chat Completion and fallback handler
│   ├── main.py                 # FastAPI ASGI App, CORS middleware, and environment configurations
│   ├── requirements.txt        # Backend dependencies (fastapi, timesfm, torch, jax, httpx, etc.)
│   └── .venv/                  # Python virtual environment (ignored in git)
├── frontend/
│   ├── index.html              # Compact Bloomberg-style Dashboard HTML structure
│   ├── style.css               # Locked Full-Viewport styling, neon glows, scrollbar styles
│   └── app.js                  # Frontend client engine, state management, currency formatters
├── .env                        # Local credentials (ignored in git)
├── .env.example                # Shared environment variable template
└── .gitignore                  # Git ignore definitions
```

---

## ⚙️ Installation & Setup

Follow these steps to run the terminal locally on your workstation:

### Prerequisite Checklist
- **Python**: Version `3.8+` (Recommended version `3.10+`)
- **Git**: Installed for version control

### 1. Clone & Navigate
Clone this repository or extract the project files to your directory:
```bash
cd "Borsa Fiyat Tahmini"
```

### 2. Configure Environment Variables
Copy the template `.env.example` file to `.env`:
```bash
cp .env.example .env
```
Open the newly created `.env` file and insert your DeepSeek API Key:
```env
DEEPSEEK_API_KEY=your_actual_deepseek_api_key_here
```

### 3. Initialize & Install Backend Dependencies
Create a Python virtual environment and activate it:

**On Windows (PowerShell):**
```powershell
python -m venv backend/.venv
backend\.venv\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
```

Upgrade `pip` and install all required modules:
```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
```

### 4. Start the Application

Start the **FastAPI Backend server** on port `8000`:
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a separate terminal window, serve the **Frontend Client** on port `3000`:
```bash
python -m http.server 3000 --directory frontend
```

### 5. Access the Terminal
Open your web browser and navigate to **[http://127.0.0.1:3000](http://127.0.0.1:3000)**.
- Input a target symbol like `THYAO.IS` (BIST aviation), `AAPL` (Nasdaq tech), or `TSLA` (Nasdaq EV) and click **Tahmin Et**.
- Visualizations, target signals with neon indicators, and explainable DeepSeek analysis will populate instantly on a single kitted viewport.
