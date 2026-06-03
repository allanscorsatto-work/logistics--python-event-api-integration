import requests
from acessoCliente import AUTH_URL, EVENT_BASE_URL, CLIENT_TOKEN


class SimuleFreteController:

    def __init__(self):
        self.auth_url = AUTH_URL
        self.event_base_url = EVENT_BASE_URL.rstrip("/")
        self.client_token = CLIENT_TOKEN
        self.auth_token = None

    # Autentica 
    def autenticar(self):

        response = requests.post(
            self.auth_url,
            data={"clientTokenApi": self.client_token},
            timeout=20
        )

        if response.status_code == 200:
            self.auth_token = response.json()["authToken"]
            print("Token autenticado com sucesso")
            return True
        else:
            raise Exception(f"Erro ao autenticar: {response.text}")
        

    def enviar_ocorrencia(self, ocorrencia: dict):

        if not self.auth_token:
            self.autenticar()

        url = f"{self.event_base_url}/hauler/notaFiscal/addEvent/"

        params = {
            "notaFiscal": ocorrencia["notaFiscal"],
            "serie": ocorrencia["Serie"],  
            "documentIssuer": ocorrencia["documentIssuer"],
            "documentClient": ocorrencia["documentClient"],
            "documentHauler": ocorrencia["documentHauler"],
            "eventDate": ocorrencia["eventDate"],
            "codeEvent": ocorrencia["codeEvent"],
            "stage": 1
        }

        print("Enviando para URL:", url)
        print("Query Params:", params)

        response = requests.post(
            url,
            params=params,  
            headers={
                "Authorization": f"Bearer {self.auth_token}"
            },
            timeout=20
        )

        print("Status:", response.status_code)
        print("Resposta:", response.text)

        #Valida se o token expirou
        if response.status_code == 401:
            print("Token expirado. Reautenticando...")
            self.autenticar()

            response = requests.post(
                url,
                params=params,
                headers={
                    "Authorization": f"Bearer {self.auth_token}"
                },
                timeout=20
            )

        if response.status_code in (200, 201):
            return True, response.json()

        return False, response.text