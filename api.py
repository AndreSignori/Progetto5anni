import requests
import flask
import json
from instagrapi import Client

# Variabili necessarie 
endpoint_ai = ""
port_ai = ""

this_endpoint = "127.0.0.1"
this_port = "5000"

app = flask.Flask(__name__)

# -----------------------------
# LOGIN INSTAGRAM
# -----------------------------
def login_insta(username: str, password: str):
    cl = Client()
    try:
        cl.login(username, password)
        return cl
    except Exception as e:
        print("Errore login Instagram:", e)
        return None

# -----------------------------
# INVIO DATI ALL'AI
# -----------------------------
def send_to_ai(payload: dict):
    try:
        url = f"http://{endpoint_ai}:{port_ai}"
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print("Errore invio AI:", e)
        return {"error": str(e)}

# -----------------------------
# ENDPOINT FLASK
# -----------------------------
@app.route('/get_serate', methods=['POST'])
def get_serate():
    data = flask.request.json

    # Esempio: estrai parametri dal body
    username = data.get("username")
    password = data.get("password")

    cl = login_insta(username, password)
    if cl is None:
        return {"error": "Login Instagram fallito"}, 400

    # Esempio: recupero post recenti
    try:
        user_id = cl.user_id_from_username(username)
        posts = cl.user_medias(user_id, 10)
    except Exception as e:
        return {"error": f"Errore recupero post: {e}"}, 500

    # Prepara dati per l'AI
    ai_payload = {
        "posts": [p.dict() for p in posts]
    }
    
    ai_response = send_to_ai(ai_payload)

    return {"status": "ok", "ai_response": ai_response}

# -----------------------------
# AVVIO SERVER
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True, host=this_endpoint, port=this_port)
