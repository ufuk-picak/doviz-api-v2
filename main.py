from fastapi import FastAPI
import requests
from datetime import datetime
import time

app = FastAPI()

def get_rates():
    # 1. TARİH VE ZAMAN MOTORU (Hep en güncel veriyi almak için)
    bugun = datetime.now().strftime("%Y-%m-%d")
    zaman_damgasi = int(time.time() * 1000)
    
    # İş Bankası Gizli API (Gişe / IS)
    api_url = f"https://www.isbank.com.tr/_vti_bin/DV.Isbank/PriceAndRate/PriceAndRateService.svc/GetFxRates?Lang=en&fxRateType=IS&date={bugun}&time={zaman_damgasi}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json"
    }

    data = {"USD": {}, "EUR": {}}

    try:
        # Bankanın kalbine bağlanıyoruz
        res = requests.get(api_url, headers=headers)
        banka_verisi = res.json()
        
        # 'Data' sepetinden sadece USD ve EUR'yu bulup çıkarıyoruz
        if "Data" in banka_verisi:
            for kur in banka_verisi["Data"]:
                code = kur.get("code")
                if code in ["USD", "EUR"]:
                    
                    # Tam istediğin gibi: effectiveRateSell (Efektif Satış) verisini çekiyoruz
                    satis = kur.get("effectiveRateSell")
                    alis = kur.get("effectiveRateBuy") # Alış da bulunsun, zararı olmaz
                    
                    # Masaüstü uygulamamızın beklediği formata (SELL) dönüştürüyoruz
                    data[code] = {"buy": alis, "sell": satis}
                    
        return data
    except Exception as e:
        return {"error": f"Veri cekilemedi: {str(e)}"}

@app.get("/")
def home():
    return {"status": "Doviz API Pro Aktif", "kurlar": "/api/rates"}

@app.get("/api/rates")
def all_rates():
    return get_rates()
