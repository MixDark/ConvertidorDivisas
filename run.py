from app import app
import webbrowser
from threading import Timer
from waitress import serve

def open_browser():
    webbrowser.open_new('http://localhost:5000')

if __name__ == "__main__":
    Timer(1, open_browser).start()
    serve(app, host='0.0.0.0', port=5000)