# AI-Powered Energy Optimization & Smart Factory Management System

An AI-assisted smart factory monitoring system designed to track machine performance, monitor energy consumption, detect abnormal operating conditions, predict potential machine failures, and analyze production downtime.

## Project Overview

This project combines real-time IoT sensor simulation, machine learning, and a web-based dashboard to demonstrate how intelligent monitoring can support industrial operations and energy optimization.

## Dashboard Screenshots

### Main Dashboard
![Main Dashboard](docs/screenshots/dashboard.png)

### Energy Analytics
![Energy Analytics](docs/screenshots/energy-analytics.png)

### AI Predictions With Graphical Representation
![AI Predictions](docs/screenshots/ai-predictions.png)

### Downtime and Recommendations
![Downtime and Recommendations](docs/screenshots/downtime-recommendations.png)

## Key Features

- **Real-Time Machine Monitoring:** Monitor multiple machines using simulated sensor readings.
- **Energy Monitoring:** Track voltage, current, power consumption, and energy usage.
- **Energy Forecasting:** Predict upcoming power consumption using a Random Forest regression model.
- **Anomaly Detection:** Identify unusual sensor readings using Isolation Forest.
- **Machine Failure Prediction:** Estimate potential machine failure risk using a trained machine learning classifier.
- **Downtime Management:** Record machine stoppages, downtime duration, availability, and reasons.
- **Energy Optimization Recommendations:** Generate recommendations based on machine energy consumption patterns.
- **Alert Management:** View and acknowledge system alerts.
- **Interactive Dashboard:** Visualize machine performance and energy analytics.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| Database | MySQL, SQLAlchemy |
| Machine Learning | Scikit-learn, Random Forest, Isolation Forest |
| Data Processing | Pandas, NumPy |
| IoT Communication | MQTT, Mosquitto |
| API Communication | REST API, Axios |
| Development Tools | VS Code, Git, GitHub |

## System Architecture

1. Sensor simulator generates machine readings.
2. MQTT transfers sensor data to the backend subscriber.
3. FastAPI processes incoming readings and stores them in MySQL.
4. Machine learning services analyze energy consumption and machine sensor data.
5. REST API endpoints provide monitoring, predictions, alerts, downtime analytics, and recommendations.
6. React dashboard displays the latest information.

## Machine Learning Modules

### Energy Forecasting
- Algorithm: Random Forest Regressor.
- Input features include time information, previous power readings, and rolling averages.
- Output: Predicted power consumption in kW.

### Anomaly Detection
- Algorithm: Isolation Forest.
- Analyzes power, voltage, and current readings.
- Identifies unusual operating patterns.

### Machine Failure Prediction
- Algorithm: Random Forest Classifier.
- Uses machine sensor parameters such as air temperature, process temperature, rotational speed, torque, and tool wear.
- Estimates failure probability and assigns a risk level.

## Project Structure

```text
AI-Powered-Energy-Optimization-Smart-Factory/
│
├── ai-assistant/
├── backend/
│   ├── routes/
│   ├── services/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   └── mqtt_subscriber.py
│
├── datasets/
│   └── ai4i2020.csv
│
├── frontend/
│   └── src/
│
├── ml-model/
│   ├── saved_models/
│   └── train_failure_model.py
│
├── mqtt/
│   └── config/
│
├── sensor-simulator/
│
├── docker-compose.yml
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- MySQL
- MQTT broker (Mosquitto)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/prathmeshdeshkar/AI-Powered-Energy-Optimization-Smart-Factory.git

cd AI-Powered-Energy-Optimization-Smart-Factory
```

### 2. Configure the backend

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Configure your database connection in the appropriate `.env` file. Refer to `.env.example` if available.

Initialize the database:

```bash
python backend/init_db.py
```

Start the backend:

```bash
uvicorn main:app --reload
```

Run this command from the `backend` directory.

Backend API documentation:

http://127.0.0.1:8000/docs

### 3. Configure the frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

### 4. Start MQTT and sensor simulation

Start your Mosquitto MQTT broker and run the MQTT subscriber and sensor simulator using the project configuration.

Refer to the respective folders for their execution instructions.

## API Modules

| Module | Functionality |
|---|---|
| Machines | Machine information and status |
| Energy | Energy readings, summaries, and forecasting |
| Anomalies | Unusual sensor reading detection |
| Failure Predictions | Machine failure risk estimation |
| Downtime | Downtime history and availability |
| Recommendations | Energy optimization insights |

## Future Improvements

- Integration with real industrial IoT sensors.
- Machine-specific anomaly detection baselines.
- Model performance monitoring and retraining.
- Role-based authentication and authorization.
- Production deployment and industrial validation.
- Advanced energy optimization algorithms.

## Disclaimer

This is an academic/portfolio demonstration project using simulated sensor data and machine learning models. Predictions and recommendations are not validated for real industrial safety or production decisions.

## Author

**Prathmesh Deshkar**

- GitHub: https://github.com/prathmeshdeshkar
- LinkedIn: https://linkedin.com/in/prathmeshdeshkar
