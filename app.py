import datetime as dt
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import requests
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherApiError(Exception):
    pass


class WeatherClient:
    def find_city(self, city_name):
        try:
            response = requests.get(
                GEOCODING_URL,
                params={"name": city_name, "count": 1, "language": "en", "format": "json"},
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise WeatherApiError("Could not reach the city lookup service.") from exc

        payload = response.json()
        results = payload.get("results") or []
        if not results:
            raise WeatherApiError(f"No city found for '{city_name}'.")

        city = results[0]
        return {
            "name": city["name"],
            "country": city.get("country", ""),
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "timezone": city.get("timezone", "auto"),
        }

    def fetch_weather(self, city):
        try:
            response = requests.get(
                FORECAST_URL,
                params={
                    "latitude": city["latitude"],
                    "longitude": city["longitude"],
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min,weather_code",
                    "timezone": city["timezone"],
                },
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise WeatherApiError("Could not retrieve weather data right now.") from exc

        return response.json()


class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather Information App")
        self.geometry("980x690")
        self.minsize(840, 610)

        self.client = WeatherClient()
        self.search_var = tk.StringVar(value="Chennai")
        self.status_var = tk.StringVar(value="Enter a city and search for live weather.")
        self.city_var = tk.StringVar(value="Weather Information")
        self.temperature_var = tk.StringVar(value="--")
        self.humidity_var = tk.StringVar(value="--")
        self.condition_var = tk.StringVar(value="--")
        self.wind_var = tk.StringVar(value="--")

        self._build_ui()

    def _build_ui(self):
        self.configure(bg="#edf3f7")
        self._configure_styles()

        header = tk.Frame(self, bg="#16324f", padx=26, pady=22)
        header.pack(fill="x")

        title_row = tk.Frame(header, bg="#16324f")
        title_row.pack(fill="x")

        title_block = tk.Frame(title_row, bg="#16324f")
        title_block.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_block,
            text="Weather Information",
            font=("Segoe UI", 24, "bold"),
            bg="#16324f",
            fg="#ffffff",
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Live conditions, humidity, wind speed, and a 7-day forecast",
            font=("Segoe UI", 10),
            bg="#16324f",
            fg="#c8d8e8",
        ).pack(anchor="w", pady=(4, 0))

        badge = tk.Label(
            title_row,
            text="Open-Meteo REST API",
            font=("Segoe UI", 10, "bold"),
            bg="#e5f2ff",
            fg="#16324f",
            padx=14,
            pady=8,
        )
        badge.pack(side="right", padx=(16, 0))

        search_row = tk.Frame(header, bg="#16324f")
        search_row.pack(fill="x", pady=(20, 0))

        city_entry = ttk.Entry(search_row, textvariable=self.search_var, font=("Segoe UI", 13), style="Search.TEntry")
        city_entry.pack(side="left", fill="x", expand=True)
        city_entry.bind("<Return>", lambda _event: self.search_weather())

        self.search_button = ttk.Button(search_row, text="Search Weather", command=self.search_weather, style="Accent.TButton")
        self.search_button.pack(side="left", padx=(12, 0), ipady=4)

        content = ttk.Frame(self, padding=(24, 22, 24, 14), style="App.TFrame")
        content.pack(fill="both", expand=True)

        summary = ttk.Frame(content, padding=18, style="Panel.TFrame")
        summary.pack(fill="x")

        ttk.Label(summary, text="Current Conditions", style="SectionTitle.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w"
        )
        ttk.Label(summary, textvariable=self.city_var, style="City.TLabel").grid(
            row=1, column=0, columnspan=4, sticky="w", pady=(4, 16)
        )

        self._add_metric(summary, 2, 0, "Temperature", self.temperature_var, "#fff4e6", "#c05621")
        self._add_metric(summary, 2, 1, "Humidity", self.humidity_var, "#e6f4ff", "#0369a1")
        self._add_metric(summary, 2, 2, "Condition", self.condition_var, "#ecfdf3", "#15803d")
        self._add_metric(summary, 2, 3, "Wind", self.wind_var, "#f5f0ff", "#6d28d9")

        for column in range(4):
            summary.columnconfigure(column, weight=1)

        forecast_section = ttk.Frame(content, style="App.TFrame")
        forecast_section.pack(fill="both", expand=True, pady=(16, 0))

        forecast_table_frame = ttk.Frame(forecast_section, padding=16, style="Panel.TFrame")
        forecast_table_frame.pack(side="left", fill="both", expand=True)

        ttk.Label(forecast_table_frame, text="7-Day Forecast", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        columns = ("date", "condition", "min", "max")
        self.forecast_table = ttk.Treeview(
            forecast_table_frame,
            columns=columns,
            show="headings",
            height=9,
            style="Forecast.Treeview",
        )
        self.forecast_table.heading("date", text="Date")
        self.forecast_table.heading("condition", text="Forecast")
        self.forecast_table.heading("min", text="Min C")
        self.forecast_table.heading("max", text="Max C")
        self.forecast_table.column("date", width=110, anchor="w")
        self.forecast_table.column("condition", width=180, anchor="w")
        self.forecast_table.column("min", width=80, anchor="center")
        self.forecast_table.column("max", width=80, anchor="center")
        self.forecast_table.tag_configure("odd", background="#f8fbfd")
        self.forecast_table.tag_configure("even", background="#ffffff")
        self.forecast_table.pack(fill="both", expand=True)

        chart_frame = ttk.Frame(forecast_section, padding=16, style="Panel.TFrame")
        chart_frame.pack(side="left", fill="both", expand=True, padx=(16, 0))

        ttk.Label(chart_frame, text="Temperature Trend", style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 12))

        self.figure = Figure(figsize=(4.5, 3.3), dpi=100, facecolor="#ffffff")
        self.axis = self.figure.add_subplot(111)
        self.axis.set_facecolor("#ffffff")
        self.axis.set_title("Daily High / Low")
        self.axis.set_ylabel("Celsius")
        self.axis.grid(True, alpha=0.25)

        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        status = ttk.Label(self, textvariable=self.status_var, anchor="w", padding=(24, 10), style="Status.TLabel")
        status.pack(fill="x")

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#edf3f7")
        style.configure("Panel.TFrame", background="#ffffff", relief="flat")
        style.configure("SectionTitle.TLabel", background="#ffffff", foreground="#1f2937", font=("Segoe UI", 13, "bold"))
        style.configure("City.TLabel", background="#ffffff", foreground="#52616f", font=("Segoe UI", 11))
        style.configure("Status.TLabel", background="#dce8f2", foreground="#425466", font=("Segoe UI", 10))
        style.configure("MetricTitle.TLabel", background="#ffffff", foreground="#667085", font=("Segoe UI", 10, "bold"))
        style.configure("MetricValue.TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 15, "bold"))
        style.configure("Search.TEntry", fieldbackground="#ffffff", bordercolor="#9fb6ca", lightcolor="#9fb6ca", padding=10)
        style.configure(
            "Accent.TButton",
            background="#f6b73c",
            foreground="#1f2937",
            bordercolor="#f6b73c",
            font=("Segoe UI", 11, "bold"),
            padding=(16, 8),
        )
        style.map("Accent.TButton", background=[("active", "#ffd166"), ("disabled", "#cbd5df")])
        style.configure(
            "Forecast.Treeview",
            background="#ffffff",
            foreground="#263238",
            fieldbackground="#ffffff",
            rowheight=31,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Forecast.Treeview.Heading",
            background="#e8f0f7",
            foreground="#1f2937",
            font=("Segoe UI", 10, "bold"),
            padding=8,
        )
        style.map("Forecast.Treeview", background=[("selected", "#cce7ff")], foreground=[("selected", "#16324f")])

    def _add_metric(self, parent, row, column, label, value_var, background, accent):
        card = tk.Frame(parent, bg=background, padx=14, pady=12, highlightbackground="#e5eaf0", highlightthickness=1)
        card.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
        tk.Label(card, text=label.upper(), font=("Segoe UI", 8, "bold"), bg=background, fg="#667085").pack(anchor="w")
        tk.Label(card, textvariable=value_var, font=("Segoe UI", 15, "bold"), bg=background, fg=accent).pack(
            anchor="w", pady=(6, 0)
        )

    def search_weather(self):
        city_name = self.search_var.get().strip()
        if not city_name:
            messagebox.showwarning("City required", "Please enter a city name.")
            return

        self._set_loading(True)
        thread = threading.Thread(target=self._load_weather, args=(city_name,), daemon=True)
        thread.start()

    def _load_weather(self, city_name):
        try:
            city = self.client.find_city(city_name)
            weather = self.client.fetch_weather(city)
        except WeatherApiError as exc:
            self.after(0, lambda: self._show_error(str(exc)))
            return
        except ValueError:
            self.after(0, lambda: self._show_error("The weather service returned an invalid response."))
            return

        self.after(0, lambda: self._render_weather(city, weather))

    def _render_weather(self, city, weather):
        current = weather.get("current", {})
        daily = weather.get("daily", {})
        condition = WEATHER_CODES.get(current.get("weather_code"), "Unknown")

        place = f"{city['name']}, {city['country']}".strip(", ")
        self.city_var.set(place)
        self.temperature_var.set(f"{current.get('temperature_2m', '--')} C")
        self.humidity_var.set(f"{current.get('relative_humidity_2m', '--')}%")
        self.condition_var.set(condition)
        self.wind_var.set(f"{current.get('wind_speed_10m', '--')} km/h")

        self._render_forecast_table(daily)
        self._render_chart(daily)

        updated_at = self._format_time(current.get("time"))
        self.status_var.set(f"Updated {updated_at} from Open-Meteo.")
        self._set_loading(False)

    def _render_forecast_table(self, daily):
        self.forecast_table.delete(*self.forecast_table.get_children())

        dates = daily.get("time", [])
        lows = daily.get("temperature_2m_min", [])
        highs = daily.get("temperature_2m_max", [])
        codes = daily.get("weather_code", [])

        for index, (date_value, low, high, code) in enumerate(zip(dates, lows, highs, codes)):
            self.forecast_table.insert(
                "",
                "end",
                values=(date_value, WEATHER_CODES.get(code, "Unknown"), f"{low:.1f}", f"{high:.1f}"),
                tags=("even" if index % 2 == 0 else "odd",),
            )

    def _render_chart(self, daily):
        self.axis.clear()

        dates = daily.get("time", [])
        lows = daily.get("temperature_2m_min", [])
        highs = daily.get("temperature_2m_max", [])
        labels = [dt.datetime.strptime(date_value, "%Y-%m-%d").strftime("%a") for date_value in dates]

        self.axis.set_facecolor("#ffffff")
        self.axis.plot(labels, highs, marker="o", linewidth=2.4, color="#e76f51", label="High")
        self.axis.plot(labels, lows, marker="o", linewidth=2.4, color="#2a9d8f", label="Low")
        self.axis.fill_between(labels, lows, highs, color="#f6b73c", alpha=0.12)
        self.axis.set_title("Daily High / Low", color="#1f2937", fontweight="bold")
        self.axis.set_ylabel("Celsius")
        self.axis.grid(True, color="#d5dee8", alpha=0.7)
        self.axis.tick_params(colors="#52616f")
        self.axis.spines["top"].set_visible(False)
        self.axis.spines["right"].set_visible(False)
        self.axis.spines["left"].set_color("#d5dee8")
        self.axis.spines["bottom"].set_color("#d5dee8")
        self.axis.legend(frameon=False)
        self.figure.tight_layout()
        self.canvas.draw()

    def _show_error(self, message):
        self.status_var.set(message)
        self._set_loading(False)
        messagebox.showerror("Weather lookup failed", message)

    def _set_loading(self, is_loading):
        self.search_button.configure(state="disabled" if is_loading else "normal")
        if is_loading:
            self.status_var.set("Fetching live weather data...")

    def _format_time(self, timestamp):
        if not timestamp:
            return "just now"
        return timestamp.replace("T", " ")


if __name__ == "__main__":
    WeatherApp().mainloop()
