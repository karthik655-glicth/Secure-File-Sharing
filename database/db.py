from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text

db = SQLAlchemy()


def ensure_file_storage_schema():
    """Add the storage identifier for deployments created before this release."""
    inspector = inspect(db.engine)
    if 'file_metadata' not in inspector.get_table_names():
        return

    columns = {column['name'] for column in inspector.get_columns('file_metadata')}
    if 'storage_name' not in columns:
        # Kept nullable for legacy rows. New uploads always receive a UUID name.
        with db.engine.begin() as connection:
            connection.execute(text('ALTER TABLE file_metadata ADD COLUMN storage_name VARCHAR(255) NULL'))
