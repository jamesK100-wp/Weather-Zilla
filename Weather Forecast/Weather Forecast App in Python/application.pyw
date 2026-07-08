# Import required modules
import sys
import datetime
import tkinter as tk
from tkinter import messagebox
import requests
from PIL import ImageTk, Image

# OpenWeatherMap API key
api_key = 'd0f4215f39312e5de368ee8edad554b8'

# Main Weather Application Class
class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window properties
        self.title("Weatherzilla - Beautiful Weather App")
        self.state('zoomed')  # Launch in full-screen mode
        self.configure(bg='#1e1e2f')  # Background color
        self.city = tk.StringVar()  # To store city input

        # Set up UI components
        self.create_gradient_background()  # Background gradient
        self.create_widgets()              # Input and display widgets
        self.update_date_time()           # Real-time clock
        self.bind('<Return>', self.get_weather)  # Bind Enter key to weather search

    def create_gradient_background(self):
        """Creates a vertical gradient background using canvas rectangles"""
        self.canvas = tk.Canvas(self, width=self.winfo_screenwidth(),
                                height=self.winfo_screenheight(), highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.draw_gradient('#0f2027', '#2c5364')  # Gradient from dark to light blue

    def draw_gradient(self, color1, color2):
        """Draw gradient using RGB interpolation"""
        width = self.winfo_screenwidth()
        height = self.winfo_screenheight()
        steps = 100  # Number of rectangles to create the gradient effect

        # Get RGB values
        r1, g1, b1 = self.winfo_rgb(color1)
        r2, g2, b2 = self.winfo_rgb(color2)

        # Calculate differences for interpolation
        r_ratio = (r2 - r1) / steps
        g_ratio = (g2 - g1) / steps
        b_ratio = (b2 - b1) / steps

        # Draw rectangles step-by-step with interpolated colors
        for i in range(steps):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))
            color = f'#{nr >> 8:02x}{ng >> 8:02x}{nb >> 8:02x}'  # Convert to hex
            y1 = int((height / steps) * i)
            y2 = int((height / steps) * (i + 1))
            self.canvas.create_rectangle(0, y1, width, y2, outline="", fill=color)

    def create_widgets(self):
        """Create and place all widgets in the app"""

        # Main content frame
        self.main_frame = tk.Frame(self.canvas, bg='#1e1e2f')
        self.canvas.create_window(self.winfo_screenwidth()//2, self.winfo_screenheight()//2,
                                  window=self.main_frame, anchor='center')

        # Title
        self.title_label = tk.Label(self.main_frame, text="Weather Detection",
                                    font=("Segoe UI Black", 50),
                                    fg='#00fff7', bg='#1e1e2f')
        self.title_label.pack(pady=(0, 40))

        # Input section
        self.input_frame = tk.Frame(self.main_frame, bg='#152f4f')
        self.input_frame.pack(pady=(0, 40), ipadx=10, ipady=10)

        # City input entry
        self.city_entry = tk.Entry(self.input_frame, textvariable=self.city,
                                   font=("Segoe UI", 22),
                                   bg='#223455', fg='white', insertbackground='white',
                                   relief='flat', width=30)
        self.city_entry.pack(side=tk.LEFT, ipady=10, padx=(10, 20))
        self.city_entry.focus_set()  # Focus cursor here on launch

        # Search button
        self.get_button = tk.Button(self.input_frame, text="Search",
                                    font=("Segoe UI Semibold", 20),
                                    bg='#00fff7', fg='#152f4f',
                                    activebackground='#00b9bf',
                                    relief='flat', padx=25, pady=7,
                                    command=self.get_weather, cursor='hand2')
        self.get_button.pack(side=tk.LEFT)

        # Button hover effects
        self.get_button.bind("<Enter>", lambda e: self.get_button.config(bg='#00b9bf'))
        self.get_button.bind("<Leave>", lambda e: self.get_button.config(bg='#00fff7'))

        # Weather information card
        self.card_frame = tk.Frame(self.main_frame, bg='#152f4f')
        self.card_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Weather icon
        self.icon_label = tk.Label(self.card_frame, bg='#152f4f')
        self.icon_label.grid(row=0, column=0, rowspan=5, padx=40, pady=20)

        # Labels for weather data
        self.city_label = tk.Label(self.card_frame, text="",
                                   font=("Segoe UI Black", 36),
                                   fg='#00fff7', bg='#152f4f')
        self.city_label.grid(row=0, column=1, sticky='w', pady=(20,10), padx=10)

        self.desc_label = tk.Label(self.card_frame, text="",
                                   font=("Segoe UI", 24),
                                   fg='white', bg='#152f4f')
        self.desc_label.grid(row=1, column=1, sticky='w', padx=10, pady=(0, 20))

        self.temp_label = tk.Label(self.card_frame, text="",
                                   font=("Segoe UI", 22),
                                   fg='white', bg='#152f4f')
        self.temp_label.grid(row=2, column=1, sticky='w', padx=10, pady=5)

        self.wind_label = tk.Label(self.card_frame, text="",
                                   font=("Segoe UI", 20),
                                   fg='white', bg='#152f4f')
        self.wind_label.grid(row=3, column=1, sticky='w', padx=10, pady=5)

        self.humidity_label = tk.Label(self.card_frame, text="",
                                       font=("Segoe UI", 20),
                                       fg='white', bg='#152f4f')
        self.humidity_label.grid(row=4, column=1, sticky='w', padx=10, pady=5)

        self.pressure_label = tk.Label(self.card_frame, text="",
                                       font=("Segoe UI", 20),
                                       fg='white', bg='#152f4f')
        self.pressure_label.grid(row=5, column=1, sticky='w', padx=10, pady=(5,20))

        # Date and time display
        self.date_label = tk.Label(self.main_frame, font=("Segoe UI", 18),
                                   fg='white', bg='#1e1e2f')
        self.date_label.pack(pady=(30, 0))

        self.time_label = tk.Label(self.main_frame, font=("Segoe UI", 18),
                                   fg='white', bg='#1e1e2f')
        self.time_label.pack()

    def update_date_time(self):
        """Update and display current date and time every second"""
        now = datetime.datetime.now()
        self.date_label.config(text=now.strftime('%A, %d %B %Y'))
        self.time_label.config(text=now.strftime('%I:%M:%S %p'))
        self.after(1000, self.update_date_time)  # Recursive timer

    def get_weather(self, event=None):
        """Fetch and display weather data for the entered city"""
        city = self.city.get().strip()

        # Validation
        if len(city) < 2:
            messagebox.showinfo("Input Error", "Please enter a valid city name.")
            return

        # API endpoint
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric'

        try:
            # Send GET request
            response = requests.get(url)
            data = response.json()

            # Error handling for wrong city name
            if data.get('cod') != 200:
                messagebox.showerror("Error", f"City not found: {city}")
                return

            # Extract weather details
            weather_desc = data['weather'][0]['description'].capitalize()
            temp = data['main']['temp']
            wind_speed = data['wind']['speed']
            humidity = data['main']['humidity']
            pressure = data['main']['pressure']
            icon_code = data['weather'][0]['icon']

            # Update UI with weather info
            self.city_label.config(text=f"Weather in {city.title()}")
            self.desc_label.config(text=weather_desc)
            self.temp_label.config(text=f"Temperature: {temp} °C")
            self.wind_label.config(text=f"Wind Speed: {wind_speed} m/s")
            self.humidity_label.config(text=f"Humidity: {humidity} %")
            self.pressure_label.config(text=f"Pressure: {pressure} hPa")

            # Load and display weather icon
            icon_url = f"http://openweathermap.org/img/wn/{icon_code}@4x.png"
            icon_response = requests.get(icon_url, stream=True)
            icon_img = Image.open(icon_response.raw).resize((160, 160), Image.ANTIALIAS)
            self.weather_icon = ImageTk.PhotoImage(icon_img)
            self.icon_label.config(image=self.weather_icon)

            self.city.set('')  # Clear input field

        except requests.exceptions.RequestException:
            messagebox.showerror("Network Error", "Unable to retrieve weather data. Please check your internet connection.")

# Launch the app
if __name__ == '__main__':
    if not api_key:
        messagebox.showerror("API Key Missing", "Please add your OpenWeatherMap API key.")
        sys.exit(1)

    app = WeatherApp()
    app.mainloop()
