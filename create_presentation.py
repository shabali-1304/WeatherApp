from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


OUTPUT_FILE = Path(__file__).with_name("Weather_Information_App_Presentation.pptx")

NAVY = RGBColor(22, 50, 79)
BLUE = RGBColor(31, 119, 180)
TEAL = RGBColor(42, 157, 143)
AMBER = RGBColor(246, 183, 60)
CORAL = RGBColor(231, 111, 81)
LIGHT_BG = RGBColor(239, 244, 248)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(31, 41, 55)
MUTED = RGBColor(82, 97, 111)


def set_slide_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, x, y, w, h, text, size=24, color=DARK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Aptos"
    return box


def add_title(slide, title, subtitle=None):
    add_textbox(slide, 0.55, 0.3, 8.6, 0.45, title, size=24, color=NAVY, bold=True)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.86), Inches(1.25), Inches(0.06))
    line.fill.solid()
    line.fill.fore_color.rgb = AMBER
    line.line.fill.background()
    if subtitle:
        add_textbox(slide, 0.55, 0.98, 8.4, 0.3, subtitle, size=10, color=MUTED)


def add_bullets(slide, items, x, y, w, h, size=15, color=DARK):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.level = 0
        paragraph.space_after = Pt(8)
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = color
        paragraph.font.name = "Aptos"
    return box


def add_card(slide, x, y, w, h, title, body, accent=BLUE):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(219, 228, 236)
    shape.shadow.inherit = False

    marker = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.09), Inches(h))
    marker.fill.solid()
    marker.fill.fore_color.rgb = accent
    marker.line.fill.background()

    add_textbox(slide, x + 0.22, y + 0.18, w - 0.38, 0.28, title, size=14, color=NAVY, bold=True)
    add_textbox(slide, x + 0.22, y + 0.58, w - 0.38, h - 0.7, body, size=10.5, color=MUTED)


def add_pill(slide, x, y, w, text, color):
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = color
    pill.line.fill.background()
    add_textbox(slide, x, y + 0.08, w, 0.16, text, size=9, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


def add_flow_node(slide, x, y, w, text, fill_color):
    node = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.52))
    node.fill.solid()
    node.fill.fore_color.rgb = fill_color
    node.line.color.rgb = WHITE
    add_textbox(slide, x + 0.05, y + 0.15, w - 0.1, 0.2, text, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


def add_arrow(slide, x, y, w):
    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(0.22))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = RGBColor(145, 164, 181)
    arrow.line.fill.background()


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.625)
    blank = prs.slide_layouts[6]

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, NAVY)
    add_textbox(slide, 0.7, 1.35, 8.6, 0.65, "Weather Information App", size=36, color=WHITE, bold=True)
    add_textbox(
        slide,
        0.72,
        2.12,
        7.8,
        0.45,
        "Python | Tkinter | Matplotlib | REST API",
        size=18,
        color=RGBColor(203, 216, 232),
    )
    add_textbox(
        slide,
        0.72,
        2.82,
        7.7,
        0.7,
        "A desktop application for real-time weather search, forecast display, and temperature visualization.",
        size=17,
        color=WHITE,
    )
    add_pill(slide, 0.72, 4.35, 1.65, "Open-Meteo API", AMBER)
    add_pill(slide, 2.55, 4.35, 1.35, "JSON Data", TEAL)
    add_pill(slide, 4.08, 4.35, 1.55, "GUI Based", CORAL)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, LIGHT_BG)
    add_title(slide, "Project Overview", "A compact weather system designed for fast and readable weather access")
    add_card(
        slide,
        0.65,
        1.45,
        2.65,
        2.75,
        "Purpose",
        "Fetch live weather information for any city and present it in a simple desktop interface.",
        BLUE,
    )
    add_card(
        slide,
        3.65,
        1.45,
        2.65,
        2.75,
        "Core Output",
        "Temperature, humidity, wind speed, condition, 7-day forecast, and graphical temperature trend.",
        TEAL,
    )
    add_card(
        slide,
        6.65,
        1.45,
        2.65,
        2.75,
        "User Benefit",
        "Clean, quick, and organized weather details without browsing multiple websites.",
        CORAL,
    )

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "Objectives")
    add_bullets(
        slide,
        [
            "Integrate a public REST API to retrieve live weather data.",
            "Parse JSON responses and extract useful weather details.",
            "Build an attractive desktop interface using Tkinter.",
            "Display current conditions and a 7-day forecast.",
            "Visualize high and low temperatures using Matplotlib.",
            "Handle invalid inputs, API failures, and network errors.",
        ],
        0.85,
        1.25,
        8.35,
        3.7,
        size=17,
    )

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, LIGHT_BG)
    add_title(slide, "System Architecture", "Client-side desktop app communicating with public weather APIs")
    nodes = [
        ("User", NAVY),
        ("Tkinter UI", BLUE),
        ("Geocoding API", TEAL),
        ("Forecast API", CORAL),
        ("JSON Parsing", BLUE),
        ("Chart & Table", NAVY),
    ]
    x = 0.45
    for index, (text, color) in enumerate(nodes):
        add_flow_node(slide, x, 2.1, 1.32, text, color)
        if index < len(nodes) - 1:
            add_arrow(slide, x + 1.36, 2.25, 0.38)
        x += 1.57
    add_bullets(
        slide,
        [
            "The user enters a city name in the desktop interface.",
            "The app retrieves latitude and longitude using the geocoding API.",
            "Weather and forecast data are fetched using the forecast API.",
            "The response is parsed and displayed as cards, table, and chart.",
        ],
        0.85,
        3.35,
        8.25,
        1.35,
        size=12.5,
        color=MUTED,
    )

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "Module Description")
    add_card(slide, 0.55, 1.25, 2.9, 1.25, "UI Module", "Search bar, weather cards, forecast table, status messages, and chart area.", BLUE)
    add_card(slide, 3.55, 1.25, 2.9, 1.25, "API Module", "Sends HTTP requests to Open-Meteo geocoding and forecast services.", TEAL)
    add_card(slide, 6.55, 1.25, 2.9, 1.25, "Parsing Module", "Extracts temperature, humidity, wind speed, conditions, and forecast values.", CORAL)
    add_card(slide, 0.55, 3.0, 2.9, 1.25, "Forecast Module", "Displays seven-day weather details in a readable table.", AMBER)
    add_card(slide, 3.55, 3.0, 2.9, 1.25, "Visualization", "Plots daily high and low temperature trends using Matplotlib.", BLUE)
    add_card(slide, 6.55, 3.0, 2.9, 1.25, "Error Handling", "Manages empty input, invalid city, API errors, and connection failures.", TEAL)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, LIGHT_BG)
    add_title(slide, "Technology Stack")
    technologies = [
        ("Python", "Main programming language", NAVY),
        ("Tkinter", "Desktop GUI development", BLUE),
        ("Requests", "HTTP requests to REST APIs", TEAL),
        ("JSON", "Weather response data format", CORAL),
        ("Matplotlib", "Temperature trend visualization", AMBER),
        ("Open-Meteo", "Free public weather API", NAVY),
    ]
    for index, (name, purpose, color) in enumerate(technologies):
        row = index // 2
        col = index % 2
        add_card(slide, 0.75 + col * 4.55, 1.15 + row * 1.25, 3.95, 0.82, name, purpose, color)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "Design Flow")
    flow_items = [
        "Start application",
        "Enter city name",
        "Validate input",
        "Fetch location",
        "Fetch weather",
        "Parse JSON",
        "Display results",
    ]
    y = 1.15
    for index, item in enumerate(flow_items):
        color = [NAVY, BLUE, TEAL, CORAL, AMBER, BLUE, NAVY][index]
        add_flow_node(slide, 1.05, y, 2.35, item, color)
        add_textbox(slide, 3.8, y + 0.12, 5.2, 0.25, f"Step {index + 1}: {item}", size=13, color=DARK, bold=index == 0)
        if index < len(flow_items) - 1:
            arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(2.0), Inches(y + 0.54), Inches(0.38), Inches(0.28))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = RGBColor(145, 164, 181)
            arrow.line.fill.background()
        y += 0.62

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, LIGHT_BG)
    add_title(slide, "Implementation Highlights")
    add_bullets(
        slide,
        [
            "WeatherClient class separates API communication from UI logic.",
            "Tkinter variables update the interface dynamically after a successful API response.",
            "Threading prevents the GUI from freezing during network requests.",
            "Forecast data is rendered in a Treeview table with alternating row colors.",
            "Matplotlib is embedded inside the Tkinter window for visual analysis.",
            "Custom exception handling improves application reliability.",
        ],
        0.85,
        1.25,
        8.4,
        3.75,
        size=15.5,
    )

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "Application Interface")
    add_card(slide, 0.75, 1.25, 2.5, 2.55, "Header", "Professional title area with search input and API badge.", NAVY)
    add_card(slide, 3.75, 1.25, 2.5, 2.55, "Weather Cards", "Colored cards display temperature, humidity, condition, and wind speed.", TEAL)
    add_card(slide, 6.75, 1.25, 2.5, 2.55, "Forecast Area", "Table and chart make forecast data easy to compare.", CORAL)
    add_textbox(slide, 0.9, 4.35, 8.1, 0.34, "The interface is designed for readability, quick scanning, and simple user interaction.", size=14, color=MUTED, align=PP_ALIGN.CENTER)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, LIGHT_BG)
    add_title(slide, "Results")
    add_card(slide, 0.65, 1.25, 2.65, 2.7, "Current Weather", "Displays city, temperature, humidity, condition, and wind speed after every search.", BLUE)
    add_card(slide, 3.65, 1.25, 2.65, 2.7, "Forecast Output", "Shows 7-day forecast values with date, condition, minimum temperature, and maximum temperature.", TEAL)
    add_card(slide, 6.65, 1.25, 2.65, 2.7, "Visual Result", "Plots daily high and low temperature trends for easier comparison.", AMBER)
    add_textbox(slide, 0.85, 4.45, 8.35, 0.3, "The system provides accurate, quick, and organized weather information in a desktop application.", size=13, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "Future Work")
    add_bullets(
        slide,
        [
            "Add weather icons for sunny, cloudy, rainy, and stormy conditions.",
            "Provide Celsius and Fahrenheit unit conversion.",
            "Include hourly forecast and air quality index details.",
            "Add dark mode and light mode theme options.",
            "Store recently searched cities for faster access.",
            "Convert the desktop app into a web or mobile application.",
        ],
        0.85,
        1.25,
        8.4,
        3.75,
        size=16,
    )

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, NAVY)
    add_textbox(slide, 0.75, 0.65, 8.4, 0.45, "Conclusion", size=30, color=WHITE, bold=True)
    add_textbox(
        slide,
        0.78,
        1.45,
        8.35,
        1.25,
        "The Weather Information App successfully demonstrates real-time API integration, JSON parsing, GUI development, exception handling, and data visualization using Python.",
        size=20,
        color=WHITE,
    )
    add_textbox(
        slide,
        0.8,
        3.35,
        8.3,
        0.6,
        "It provides a simple, attractive, and practical desktop solution for viewing current weather and forecast details.",
        size=17,
        color=RGBColor(203, 216, 232),
    )
    add_textbox(slide, 0.8, 4.65, 8.3, 0.32, "Thank You", size=18, color=AMBER, bold=True, align=PP_ALIGN.CENTER)

    slide = prs.slides.add_slide(blank)
    set_slide_background(slide, WHITE)
    add_title(slide, "References")
    add_bullets(
        slide,
        [
            "Python Documentation: https://docs.python.org/3/",
            "Tkinter Documentation: https://docs.python.org/3/library/tkinter.html",
            "Requests Library: https://requests.readthedocs.io/",
            "Matplotlib Documentation: https://matplotlib.org/stable/",
            "Open-Meteo Weather API: https://open-meteo.com/",
            "Open-Meteo Geocoding API: https://open-meteo.com/en/docs/geocoding-api",
        ],
        0.8,
        1.25,
        8.6,
        3.8,
        size=13.5,
    )

    prs.save(OUTPUT_FILE)


if __name__ == "__main__":
    build_deck()
    print(OUTPUT_FILE)
