from dotenv import load_dotenv

load_dotenv()

from users import create_app

app = create_app("development")


if __name__ == "__main__":
    app.run(port=app.config["PORT"])
