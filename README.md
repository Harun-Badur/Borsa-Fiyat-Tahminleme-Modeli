# Yapay Zeka Destekli Çok Faktörlü Finansal Tahminleme Terminali

Google'ın **TimesFM 2.5** (Zaman Serisi Hazır Modeli) ile **DeepSeek-V3** Chat Completions modellerini bir araya getirerek Açıklanabilir Yapay Zeka (XAI) destekli hisse senedi tahminleri sunan, kurumsal düzeyde ve gerçek zamanlı bir finansal analiz terminali. Sistem; Brent Petrol, SOXX Yarı İletken, Lityum ve Metal endeksleri gibi sektörel ve makroekonomik dışsal değişkenleri dinamik dışsal değişken (dynamic covariates) haritalaması kullanarak entegre eder.

---

## 🚀 Temel Özellikler

1. **Çok Değişkenli Zaman Serisi Tahmini**: Google TimesFM 2.5 ile güçlendirilmiş, dinamik dışsal değişkenleri (makro ve sektörel göstergeler) kullanarak varlık fiyatlarını 7 işlem günü sonrasına tahmin eder.
2. **Dinamik Sektörel Dışsal Değişkenler**: Hedef hisse senetlerinin kendi finansal maliyet sürücüleriyle (örn. Havacılık için Brent Petrol, Yarı İletkenler için SOXX) otomatik olarak eşleştirilmesi ve ölçeklendirilmesi.
3. **Açıklanabilir Yapay Zeka (XAI) Analizi**: Entegre DeepSeek-V3 modeli, bir Wall Street kantitatif analisti gibi çalışarak TimesFM tahminleri ile dışsal göstergeler arasındaki ilişkileri açıklayan kurumsal Türkçe gerekçe raporları üretir.
4. **Tam Ekran Premium Arayüz (Full-Viewport UI)**: Canlı finansal metrik kartları (Mevcut Fiyat, 7 Günlük Hedef, Yapay Zeka Sinyali), özel kaydırılabilir raporlar ve responsive Chart.js görselleştirmesi içeren, Bloomberg tarzı kilitli bir ekran düzeni.

---

## 📈 Finansal Metodoloji

Sistem, hem evrensel makro göstergeleri hem de sektöre özel belirteçleri işlem günleri bazında sol birleştirme (left-join) ve ileriye dönük boşluk doldurma (`ffill()`) temizleme yöntemleriyle dinamik olarak veri tabanına entegre eder.

| Hisse Kodu / Kategori | Varlık Adı | Dinamik Dışsal Değişken | Finansal Gerekçe / Amaç |
| :--- | :--- | :--- | :--- |
| **THYAO.IS** / **PGSUS.IS** | Türk Hava Yolları / Pegasus | **BZ=F** (Brent Petrol) | Havacılık marjları için birincil operasyonel yakıt maliyeti endeksi. |
| **AAPL** / **ASELS.IS** | Apple / Aselsan | **SOXX** (PHLX Yarı İletken ETF) | Donanım üreticisi marjları için kritik çip tedarik zinciri endeksi. |
| **TSLA** / **FROTO.IS** | Tesla / Ford Otosan | **LIT** (Küresel Lityum ETF) | Elektrikli araç değerlemesini yönlendiren batarya ham madde maliyet endeksi. |
| **EREGL.IS** / **KRDMD.IS** | Erdemir / Kardemir | **XME** (Metaller ve Madencilik ETF) | Ağır sanayi takibi için küresel demir cevheri, çelik ve madencilik endeksleri. |
| **Makro Gösterge** | BIST 100 Endeksi | **XU100.IS** | Yerel hisse senedi piyasası momentumunu temsil eder. |
| **Makro Gösterge** | Dolar / TL Kuru | **USDTRY=X** | Döviz dalgalanmalarını ve kur riski maruziyetini yakalar. |
| **Makro Gösterge** | CBOE Volatilite Endeksi | **^VIX** | Küresel korku, kuyruk riski ve piyasa belirsizliğini ölçer. |

---

## 📂 Mimari Yapı Şeması

```text
Borsa Fiyat Tahmini/
├── backend/
│   ├── services/
│   │   ├── ai_service.py       # Dinamik dışsal değişken dolgulu TimesFM 2.5 tahmin motoru
│   │   ├── stock_service.py    # ffill().bfill() temizlemeli çok faktörlü yfinance birleştiricisi
│   │   └── llm_service.py      # Asenkron DeepSeek Chat Completion ve hata yakalama yönetimi
│   ├── main.py                 # FastAPI ASGI uygulaması, CORS ayarları ve çevre yapılandırmaları
│   ├── requirements.txt        # Backend bağımlılıkları (fastapi, timesfm, torch, jax, httpx vb.)
│   └── .venv/                  # Python sanal ortamı (git tarafından yoksayılır)
├── frontend/
│   ├── index.html              # Kompakt Bloomberg tarzı Dashboard HTML yapısı
│   ├── style.css               # Kilitli Full-Viewport tasarımı, neon efektleri, scrollbar stilleri
│   └── app.js                  # Ön yüz istemci motoru, durum yönetimi, para birimi formatlayıcıları
├── .env                        # Yerel kimlik bilgileri (git tarafından yoksayılır)
├── .env.example                # Paylaşılan çevre değişkeni şablonu
└── .gitignore                  # Git yoksayma tanımları
```

---

## ⚙️ Kurulum ve Yapılandırma

Terminali yerel makinenizde çalıştırmak için aşağıdaki adımları takip edin:

### Önkoşul Kontrol Listesi
- **Python**: Sürüm `3.8+` (Önerilen sürüm `3.10+`)
- **Git**: Sürüm kontrolü için kurulu olmalıdır

### 1. Proje Dizinine Geçiş
Depoyu kopyalayın veya proje dosyalarını dizininize çıkartın:
```bash
cd "Borsa Fiyat Tahmini"
```

### 2. Çevre Değişkenlerini Yapılandırın
Şablon `.env.example` dosyasını `.env` olarak kopyalayın:
```bash
cp .env.example .env
```
Yeni oluşturulan `.env` dosyasını açın ve DeepSeek API anahtarınızı ekleyin:
```env
DEEPSEEK_API_KEY=your_actual_deepseek_api_key_here
```

### 3. Sanal Ortamı Başlatın & Bağımlılıkları Yükleyin
Bir Python sanal ortamı oluşturun ve aktif hale getirin:

**Windows üzerinde (PowerShell):**
```powershell
python -m venv backend/.venv
backend\.venv\Scripts\Activate.ps1
```

**macOS/Linux üzerinde:**
```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
```

`pip` aracını güncelleyin ve gerekli tüm modülleri yükleyin:
```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
```

### 4. Uygulamayı Başlatın

**FastAPI Backend** sunucusunu `8000` portunda çalıştırın:
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Ayrı bir terminal penceresinde, **Frontend İstemcisini** `3000` portunda yayınlayın:
```bash
python -m http.server 3000 --directory frontend
```

### 5. Terminale Erişin
Web tarayıcınızı açın ve **[http://127.0.0.1:3000](http://127.0.0.1:3000)** adresine gidin.
- Arama kutusuna `THYAO.IS` (BIST havacılık), `AAPL` (Nasdaq teknoloji) veya `TSLA` (Nasdaq elektrikli araç) gibi bir kod girin ve **Tahmin Et** butonuna tıklayın.
- Tahmin grafiği, neon göstergeli sinyaller ve açıklanabilir DeepSeek analizleri tek bir ekran düzeninde anında görüntülenecektir.
