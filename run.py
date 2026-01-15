import click
import sys
from app import create_app
from app.utils.db import db
from sqlalchemy import text

app = create_app()

@app.cli.command()
def init_db():
    """Inicializar la base de datos."""
    with app.app_context():
        db.create_all()
        click.echo("Base de datos inicializada exitosamente")

@app.cli.command()
def reset_db():
    """Resetear la base de datos (elimina y recrea todas las tablas)."""
    with app.app_context():
        db.drop_all()
        db.create_all()
        click.echo("Base de datos reseteada exitosamente")

if __name__ == "__main__":
    # Si se pasan argumentos, ejecutar comandos CLI
    if len(sys.argv) > 1 and sys.argv[1] in ['init-db', 'reset-db']:
        if sys.argv[1] == 'init-db':
            with app.app_context():
                db.create_all()
                print("Base de datos inicializada exitosamente")
        elif sys.argv[1] == 'reset-db':
            with app.app_context():
                db.drop_all()
                db.create_all()
                print("Base de datos reseteada exitosamente")
    else:
        # Correr la aplicación normalmente
        with app.app_context():
            try:
                db.session.execute(text("SELECT 1"))
                print("Connection with database successful")
                db.create_all()
                print("Tablas creadas exitosamente")
            except Exception as e:
                print(f"Error connecting to the database: {e}")

        app.run(debug=True)