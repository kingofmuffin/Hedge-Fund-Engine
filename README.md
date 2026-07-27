# Hedge Fund Execution Engine 📈

A containerized backend API built with **FastAPI** and **PostgreSQL** that simulates paper trading, crypto wallet management, and multi-user portfolio tracking with basic arbitrage logic.

I built this project to practice core backend engineering concepts: relational database modeling with SQLAlchemy, secure JWT authentication, transactional integrity, and containerization using Docker.

---

## 🛠️ Tech Stack

- **Framework:** FastAPI
- **Database & ORM:** PostgreSQL + SQLAlchemy
- **Authentication:** JWT (JSON Web Tokens) with Bcrypt password hashing
- **Environment & Deploy:** Docker & Docker Compose
- **Data Validation:** Pydantic v2

---

## ✨ Features

- **Authentication & Security:** User registration and login endpoints returning JWT bearer tokens. Password hashing using Bcrypt.
- **Wallet & Portfolio Management:** Relational modeling (One-to-Many) linking users to their multi-currency mock wallets.
- **Paper Trading Mechanics:** Executes simulated buy/sell orders while maintaining database consistency (`db.rollback()` on failure).
- **Environment Security:** Sensitive configuration (database URLs, secret keys) decoupled into `.env` files and excluded from Git tracking.
- **One-Command Setup:** Both the FastAPI app and PostgreSQL database are orchestated using Docker Compose.

---

## 🏗️ Basic System Flow

```text
 Client / Swagger UI
        │
        ▼ (HTTP / REST)
 ┌──────────────┐       ┌────────────────────────┐
 │   FastAPI    │ ────> │   PostgreSQL Database  │
 │   Backend    │ <──── │   (Users, Wallets,     │
 └──────────────┘       │    Transactions)       │
                        └────────────────────────┘


## 🚀 How to Run

### Prerequisites
- [Docker Desktop](https://www.docker.com/) installed and running.

### Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   cd YOUR_REPOSITORY
   ```

2. **Create a `.env` file in the root directory:**
   ```env
   POSTGRES_USER=admin
   POSTGRES_PASSWORD=your_password
   POSTGRES_DB=arbitraj_db
   SECRET_KEY=your_secret_key
   ALGORITHM=HS256
   ```

3. **Build and start containers:**
   ```bash
   docker compose up --build
   ```

4. **Test the endpoints:**
   Open your browser and navigate to the interactive docs at:
   `http://localhost:8000/docs`