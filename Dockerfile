# 1. TEMEL İŞLETİM SİSTEMİ VE PYTHON SÜRÜMÜ (Temel atıyoruz)
FROM python:3.11-slim

# 2. KONTEYNER İÇİNDEKİ ÇALIŞMA ALANI (Şantiyeyi kuruyoruz)
WORKDIR /app

# 3. KÜTÜPHANE LİSTESİNİ İÇERİ AL VE KUR (Malzemeleri getir)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. KODLARIN TAMAMINI İÇERİ KOPYALA (Binayı dik)
COPY . .

# 5. DIŞARIYA AÇILACAK KAPI (FastAPI'nin yayın yapacağı port)
EXPOSE 8000

# 6. KONTEYNER ÇALIŞTIĞINDA ATEŞLENECEK MOTOR KOMUTU
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]