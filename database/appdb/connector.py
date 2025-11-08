from database.datadb.connector import SQLiteConnector, PostgreSQLConnector

# basedb = SQLiteConnector("./database/appdb/app.db")

basedb = PostgreSQLConnector(
    "postgres", "postgres", "host.docker.internal", 5434, "test"
)
