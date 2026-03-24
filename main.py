from fastapi import FastAPI
import requests
from bs4 import BeautifulSoup

app = FastAPI()

def get_rates():
    url = "https://www.isbank.com.tr/en/foreign-exchange-rates"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    data = {"USD": {}, "EUR": {}}

    try:
        res = requests.get(url, headers=headers)
        soup = BeautifulSoup(res.text, "html.parser")
        rows = soup.find_all("tr")

        for row in rows:
            cols = row.find_all("td")
            if len(cols) > 2:
                text = cols[0].text.strip()
                if "USD" in text:
                    data["USD"] = {"buy": cols[1].text.strip(), "sell": cols[2].text.strip()}
                elif "EUR" in text:
                    data["EUR"] = {"buy": cols[1].text.strip(), "sell": cols[2].text.strip()}
        return data
    except:
        return {"error": "Veri cekilemedi"}

@app.get("/")
def home():
    return {"status": "Doviz API Pro Aktif", "kurlar": "/api/rates"}

@app.get("/api/rates")
def all_rates():
    return get_rates()