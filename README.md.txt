# 🚀 Hedge Fund Execution Engine

> Bu proje; modern bir FinTech altyapısının, modüler ve kurumsal standartlarda FastAPI & PostgreSQL kullanılarak sıfırdan inşa edilmiş backend mimarisidir.

---

## 🏗️ Sistem Mimarisi & Öne Çıkan Özellikler

Proje, standart bir "To-Do" uygulamasının çok ötesinde, gerçek dünya finansal muhasebe standartlarına uygun olarak tasarlanmıştır:

1. **İlişkisel Veritabanı Mimarisi (SQLAlchemy ORM):**
   - **User & Wallet:** Her kullanıcının bireysel bir sanal cüzdanı bulunur.
   - **Many-to-Many Fon / Havuz Yatırımları (`PoolInvestment`):** Kullanıcıların birden fazla yatırım havuzuna ortak olabildiği, havuzların ise birden fazla yatırımcıdan sermaye topladığı gelişmiş bir hedge fund fon yönetimi.
   - **Portfolio Allocation (Portföy Dağılımı):** Havuzların içerisindeki varlık dağılımını tutan `Position` tabloları.

2. **Rol Tabanlı Yetkilendirme (RBAC - Role Based Access Control):**
   - `Admin`, `Manager` ve `User` olmak üzere katmanlı rütbe sistemi. Python sınıfları (`RoleChecker`) üzerinden dinamik kapı korumaları.

3. **Çift Taraflı İşlem Masası (Trading & Audit Trail):**
   - **Bireysel Paper Trading:** Kullanıcıların kendi cüzdan bakiyeleriyle sanal al-sat yapabilmesi.
   - **Kurumsal Fon İşlemleri:** Havuz yöneticilerinin (Manager) toplanan sermaye ile varlık alıp satabildiği (`BUY/SELL`), bakiyelerin otomatik güncellendiği ve tüm operasyonların `Transaction` tablosuna zaman damgasıyla mühürlendiği yapı.
   - **Atomicity (Bütünlük):** `db.commit()` ve `rollback` prensipleriyle finansal verilerde tutarsızlık/eksi bakiye oluşmasını engelleyen kalkanlar.

4. **Güvenlik Standartları:**
   - **Bcrypt** şifreleme motoru ile şifrelerin güvenli bir şekilde saklanması.
   - **JWT (JSON Web Token)** tabanlı kimlik doğrulama.
   - Hassas verilerin `.env` çevresel değişkenleriyle izole edilmesi.

---

## 🔌 API Uç Noktaları (Endpoints) Referansı

Sistemi Swagger UI (`/docs`) üzerinden test ederken kullanabileceğin ana operasyon kapıları:

### Kimlik Doğrulama (Auth)
- `POST /register`: Sisteme yeni kullanıcı kaydı (Rol seçimiyle: User/Manager).
- `POST /login`: OAuth2 standardında giriş yapıp JWT (Access Token) alma.

### Bireysel Cüzdan & Paper Trading
- `POST /wallet/trade`: Kullanıcının kendi cüzdan bakiyesiyle sanal varlık alım/satımı yapması.

### Hedge Fund & Havuz Yönetimi (Pools)
- `POST /pools/`: Yeni yatırım havuzu oluşturma (Sadece **Manager** ve **Admin**).
- `POST /pools/{pool_id}/invest`: Havuza dışarıdan sermaye yatırma (Yatırımcı).
- `POST /pools/{pool_id}/trade`: Havuz yöneticisinin toplanan parayla al-sat yapması (Sadece ilgili **Manager**).
- `GET /pools/{pool_id}/trades`: Havuzun geçmiş tüm alım-satım hareketlerinin listelenmesi.

---

## 🛠️ Kullanılan Teknolojiler

- **Dil:** Python 3.10+
- **Framework:** FastAPI (Asenkron & Hızlı API Mimarisi)
- **Veritabanı & ORM:** PostgreSQL & SQLAlchemy (Relational Mapping)
- **Veri Doğrulama:** Pydantic v2
- **Güvenlik:** `python-jose` (JWT), `passlib` (Bcrypt)
- **Sunucu:** Uvicorn (ASGI Server)

---

## ⚙️ Kurulum ve Yerelde Ayağa Kaldırma

Projeyi kendi bilgisayarında (lokalde) çalıştırmak için sırasıyla şu adımları takip edebilirsin:

1. **Repoyu Klonla:**
   `git clone https://github.com/KULLANICI_ADIN/REPO_ADIN.git`
   `cd REPO_ADIN`

2. **Sanal Ortam (Virtual Environment) Oluştur ve Aktifleştir:**
   `python -m venv venv`
   *(Windows için)* `venv\Scripts\activate`
   *(Mac/Linux için)* `source venv/bin/activate`

3. **Gerekli Kütüphaneleri Yükle:**
   `pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic python-jose[cryptography] passlib[bcrypt] python-multipart python-dotenv`

4. **Çevresel Değişkenler (`.env`) Dosyası Oluştur:**
   Kök dizinde `.env` adında bir dosya oluştur ve veritabanı bağlantı adresini yaz:
   `DATABASE_URL=postgresql://kullanici_adin:sifren@localhost:5432/veritabani_adin`
   `SECRET_KEY=senin_guvenli_gizli_anahtar_kelimen`

5. **Sunucuyu Ateşle:**
   `uvicorn main:app --reload`

6. **API Dokümantasyonuna (Swagger UI) Git:**
   Tarayıcında `http://127.0.0.1:8000/docs` adresine giderek tüm sistemi interaktif olarak test edebilirsin!

---

## 📁 Proje Klasör Yapısı

```text
arbitraj_api/
├── main.py            # FastAPI ana uygulama ve yönlendirici merkezi
├── models.py          # SQLAlchemy veritabanı tabloları ve ilişkileri (ORM)
├── schemas.py         # Pydantic v2 veri doğrulama ve gümrük maskeleri
├── crud.py            # Veritabanı ile konuşan işçi fonksiyonları ve iş zekası
├── security.py        # JWT token ve Bcrypt şifreleme motoru
├── database.py        # PostgreSQL bağlantı motoru ve oturum yönetimi
├── .env               # Gizli çevresel değişkenler (GitHub'da yer almaz)
└── .gitignore         # Git süzgeci (venv, .env ve önbellekleri dışarıda tutar)