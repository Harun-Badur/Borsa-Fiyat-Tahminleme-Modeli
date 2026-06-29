// Stock Predictor - Frontend Logic with Chart.js Integration

document.addEventListener('DOMContentLoaded', () => {
    const forecastForm = document.getElementById('forecastForm');
    const tickerInput = document.getElementById('tickerInput');
    const submitBtn = document.getElementById('submitBtn');
    const errorContainer = document.getElementById('errorContainer');
    const errorMessage = document.getElementById('errorMessage');
    const chartTitle = document.getElementById('chartTitle');
    const tickerBadge = document.getElementById('tickerBadge');

    // Metrics Cards references
    const metricsContainer = document.getElementById('metricsContainer');
    const currentPriceVal = document.getElementById('currentPriceVal');
    const targetPriceVal = document.getElementById('targetPriceVal');
    const signalVal = document.getElementById('signalVal');
    const signalCard = document.getElementById('signalCard');

    // AI Analysis Panel references
    const aiAnalysisText = document.getElementById('aiAnalysisText');

    let stockChart = null; // Chart.js instance holder

    // Handle form submission
    forecastForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const ticker = tickerInput.value.trim().toUpperCase();
        if (!ticker) return;

        // Reset UI states
        hideError();
        setLoadingState(true);
        aiAnalysisText.innerText = "Yapay zeka gerekçe raporu hazırlanıyor...";
        aiAnalysisText.classList.add("loading-pulse");

        try {
            // Fetch data from FastAPI backend
            const response = await fetch(`http://127.0.0.1:8000/api/forecast/${ticker}`);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const message = errorData.detail || `Hata Kodu: ${response.status}`;
                throw new Error(message);
            }

            const data = await response.json();
            
            // Render the stock chart
            renderChart(data);
            
            // Update metric cards
            updateMetricCards(data);

            // Update AI Analysis Report
            aiAnalysisText.innerText = data.ai_analysis || "";
            aiAnalysisText.classList.remove("loading-pulse");

            // Update Ticker badge and chart title
            tickerBadge.textContent = data.ticker;
            tickerBadge.classList.remove('hidden');
            chartTitle.textContent = `${data.ticker} - Hisse Fiyat Grafiği`;

        } catch (error) {
            console.error("Fetch error:", error);
            metricsContainer.classList.add('hidden');
            aiAnalysisText.innerText = "Hata oluştu. Analiz raporu hazırlanamadı.";
            aiAnalysisText.classList.remove("loading-pulse");
            showError(`Veriler yüklenirken bir hata oluştu: ${error.message}. Lütfen hisse kodunu (örneğin Türkiye hisseleri için sonuna .IS ekleyerek, örn: THYAO.IS) kontrol edin ve backend sunucusunun çalıştığından emin olun.`);
        } finally {
            setLoadingState(false);
        }
    });

    /**
     * Updates the financial metric cards dynamically
     */
    function updateMetricCards(data) {
        if (data.current_price === undefined || data.target_price === undefined || !data.signal) {
            metricsContainer.classList.add('hidden');
            return;
        }

        // Format currency strings (Turkish Stocks usually TRY, US usually USD. Since we return generic values, USD format is standard)
        const currencySymbol = data.ticker.endsWith('.IS') ? '₺' : '$';
        
        // Custom simple formatting for currency
        const formatPrice = (val) => {
            return `${currencySymbol}${val.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        };

        currentPriceVal.textContent = formatPrice(data.current_price);
        targetPriceVal.textContent = formatPrice(data.target_price);
        signalVal.textContent = data.signal;

        // Reset old signal classes
        signalCard.classList.remove('signal-al', 'signal-sat', 'signal-tut');

        // Apply new signal class based on signal value
        const sig = data.signal.toUpperCase();
        if (sig === 'AL') {
            signalCard.classList.add('signal-al');
        } else if (sig === 'SAT') {
            signalCard.classList.add('signal-sat');
        } else {
            signalCard.classList.add('signal-tut');
        }

        // Reveal metrics container
        metricsContainer.classList.remove('hidden');
    }

    /**
     * Toggles the loading state of the submit button and inputs
     */
    function setLoadingState(isLoading) {
        if (isLoading) {
            submitBtn.disabled = true;
            submitBtn.classList.add('loading');
            tickerInput.disabled = true;
        } else {
            submitBtn.disabled = false;
            submitBtn.classList.remove('loading');
            tickerInput.disabled = false;
        }
    }

    /**
     * Displays error message to the user
     */
    function showError(message) {
        errorMessage.textContent = message;
        errorContainer.classList.remove('hidden');
    }

    /**
     * Hides the error container
     */
    function hideError() {
        errorContainer.classList.add('hidden');
    }

    /**
     * Renders/updates the Chart.js line chart
     */
    function renderChart(data) {
        const ctx = document.getElementById('stockChart').getContext('2d');
        
        const historical = data.historical || [];
        const forecast = data.forecast || [];
        
        if (historical.length === 0) {
            showError("Hisse senedine ait geçmiş veri bulunamadı.");
            return;
        }

        // Combine all labels (dates)
        const historicalLabels = historical.map(item => item.date);
        const forecastLabels = forecast.map(item => item.date);
        const allLabels = [...historicalLabels, ...forecastLabels];

        // Prepare continuous line dataset arrays
        const historicalClose = historical.map(item => item.close);
        
        // Pad historical values with nulls for the forecast section
        const paddedHistoricalData = [
            ...historicalClose,
            ...Array(forecast.length).fill(null)
        ];

        // The forecast line starts from the last historical point so that the lines connect seamlessly.
        const lastHistoricalClose = historicalClose[historicalClose.length - 1];
        
        // Pad forecast values with nulls for the historical section, then append forecast values
        const paddedForecastData = [
            ...Array(historicalClose.length - 1).fill(null),
            lastHistoricalClose,
            ...forecast.map(item => item.close)
        ];

        // Destroy previous chart instance if exists
        if (stockChart) {
            stockChart.destroy();
        }

        // Create new Chart
        stockChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: allLabels,
                datasets: [
                    {
                        label: 'Geçmiş Veri (6 Ay)',
                        data: paddedHistoricalData,
                        borderColor: '#3b82f6', // Premium blue
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        borderWidth: 2,
                        pointRadius: 0, // Keep it clean, no points on historic data unless hovered
                        pointHoverRadius: 5,
                        fill: true,
                        tension: 0.15
                    },
                    {
                        label: '7 Günlük Tahmin',
                        data: paddedForecastData,
                        borderColor: '#10b981', // Premium green
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        borderWidth: 2.5,
                        borderDash: [5, 5], // Dashed line for forecast
                        pointRadius: 4, // Points for forecast values
                        pointBackgroundColor: '#10b981',
                        pointHoverRadius: 6,
                        fill: false,
                        tension: 0.15
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: '#e5e7eb',
                            font: {
                                family: 'Inter',
                                size: 12,
                                weight: 500
                            },
                            usePointStyle: true,
                            padding: 20
                        }
                    },
                    tooltip: {
                        backgroundColor: '#1e293b',
                        titleColor: '#f3f4f6',
                        bodyColor: '#f3f4f6',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1,
                        padding: 12,
                        cornerRadius: 8,
                        titleFont: {
                            family: 'Inter',
                            weight: 600
                        },
                        bodyFont: {
                            family: 'Inter'
                        },
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'USD' }).format(context.parsed.y);
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(255, 255, 255, 0.03)',
                            drawTicks: false
                        },
                        ticks: {
                            color: '#9ca3af',
                            font: {
                                family: 'Inter',
                                size: 11
                            },
                            maxTicksLimit: 12 // Keeps X-axis clean
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)',
                            drawTicks: false
                        },
                        ticks: {
                            color: '#9ca3af',
                            font: {
                                family: 'Inter',
                                size: 11
                            },
                            callback: function(value) {
                                return '$' + value.toFixed(2);
                            }
                        }
                    }
                }
            }
        });
    }
});
