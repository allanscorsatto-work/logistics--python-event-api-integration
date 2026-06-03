from dotenv import dotenv_values

config = dotenv_values(".env") #Pega as informações do arquivo .env

EVENT_BASE_URL = config["EVENT_BASE_URL"]
CLIENT_TOKEN = config["CLIENT_TOKEN"]
AUTH_URL = config["AUTH_URL"]

