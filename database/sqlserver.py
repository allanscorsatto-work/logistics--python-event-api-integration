import pyodbc
from dotenv import dotenv_values


class SqlServerDB:

    def __init__(self):
        env_path = "sqlServer.env"
        self.config = dotenv_values(env_path)

        self.connection = self.__conecta_banco()
        self.cursor = self.connection.cursor()

    def __conecta_banco(self):

        driver = self.config.get("DRIVER")
        host = self.config.get("DBHOST")
        port = self.config.get("DBPORT")
        database = self.config.get("DBNAME")
        user = self.config.get("DBUSER")
        password = self.config.get("DBPASS")

        conn_str = (
            f"DRIVER={{{driver}}};"
            f"SERVER={host},{port};"
            f"DATABASE={database};"
            f"UID={user};"
            f"PWD={password};"
            f"TrustServerCertificate=yes;"
        )

        # print("Conectando com string:")
        # print(conn_str)  # DEBUG TEMPORÁRIO

        return pyodbc.connect(conn_str)


def fetchall(cursor):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]