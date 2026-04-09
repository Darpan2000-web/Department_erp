from flask import Flask
from models import create_table
from routes import register_routes

app = Flask(__name__)

create_table()
register_routes(app)

if __name__ == "__main__":
    app.run(debug=True)