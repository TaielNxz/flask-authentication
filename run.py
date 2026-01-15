from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    with app.app_context():
        try:
            db.session.execute(text("SELECT 1"))
            print("Connection with database successful")
        except Exception as e:
            print(f"Error connecting to the database: {e}")

    app.run(debug=True)