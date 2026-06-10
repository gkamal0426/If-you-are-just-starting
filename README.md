# Straddle Trading Automation (Python)

This project was my first attempt at learning Python modular approach while building an automated trading system using broker APIs.  
It demonstrates how to structure a trading application with modular components for order entry, strike selection, and trade management.

---

## 📂 Project Structure

- **order_entry/**  
  Handles order placement and validation (`order_entry_check.py`, `executor.py`).

- **order_manager/**  
  Manages active orders, reporting, and utilities (`handler.py`, `reports.py`, `utils.py`).

- **strikes_selector/**  
  Logic for selecting strikes and strategies (`selector.py`, `strategies.py`).

- **trade_manager/**  
  Core trade management, heartbeat monitoring, notifications, and supervision (`core.py`, `heartbeat.py`, `inform.py`, `supervisor.py`, `utils.py`).

---

## ⚙️ Features

- Automated order entry and execution
- Strategy-based strike selection
- Trade supervision and heartbeat monitoring
- Modular design for scalability
- Logging and reporting utilities

---

## 🚀 Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/gkamal0426/If-you-are-just-starting.git
   cd If-you-are-just-starting
