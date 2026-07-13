# Weather Information App

A desktop weather application built with Python, Tkinter, Matplotlib, and the public Open-Meteo REST API.

## Features

- Retrieves real-time weather data using HTTP requests.
- Parses JSON responses for temperature, humidity, wind speed, conditions, and a 7-day forecast.
- Displays forecast details in a Tkinter table.
- Visualizes daily high and low temperatures with Matplotlib.
- Handles missing city names, failed API calls, invalid responses, and unknown locations with user-friendly errors.

## Run

```powershell
cd weather_app
python -m pip install -r requirements.txt
python app.py
```

The app uses Open-Meteo and does not require an API key.
