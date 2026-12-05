""" ================================================================================================
Institute....: Universidad Técnica Nacional
Campus.......: Pacífico
Career.......: Tecnologías de Información
Period.......: 3-2025
Document.....: api_articulos.py
Goals........: API articulos con comentarios
Professor....: Jorge Ruiz (york)
Student......: Melanie Rodriguez Parrales y Nancy Mendez
================================================================================================"""
# -------------------------------------------------------
# Import libraries API service support
# -------------------------------------------------------
from datetime import datetime
import random

from flask import Flask, jsonify, abort, make_response, request
from flask_cors import CORS


# -------------------------------------------------------
# Create flask application
# -------------------------------------------------------
app = Flask(__name__)
CORS(app)

# -------------------------------------------------------
# Make the WSGI interface available at the top level so
# fastcgi can get it.
# -------------------------------------------------------
wsgi_app = app.wsgi_app

# -------------------------------------------------------
# Create connection with MongoDB
# -------------------------------------------------------
from pymongo import MongoClient

def contextDB():
    conex = MongoClient(host=['127.0.0.1:27017'])
    conexDB = conex.apiar
    return conexDB


# -------------------------------------------------------
# Create local API functions
# -------------------------------------------------------
def token():
    ahora = datetime.now()
    antes = datetime.strptime("1970-01-01", "%Y-%m-%d")
    return str(hex(abs((ahora - antes).seconds) * random.randrange(10000000)).split('x')[-1]).upper()


# -------------------------------------------------------
# Error control, httpRequest rules
# -------------------------------------------------------
@app.errorhandler(400)
def bad_request(error):
    return make_response(jsonify({'error': 'Bad request....!'}), 400)

@app.errorhandler(401)
def unauthorized(error):
    return make_response(jsonify({'error': 'Unauthorized....!'}), 401)

@app.errorhandler(403)
def forbiden(error):
    return make_response(jsonify({'error': 'Forbidden....!'}), 403)

@app.errorhandler(404)
def not_found(error):
    return make_response(jsonify({'error': 'Not found....!'}), 404)

@app.errorhandler(500)
def server_error(error):
    return make_response(jsonify({'error': 'Internal Server Error....!'}), 500)


# --------------------------------------------------
# Create routes and article control functions
# --------------------------------------------------
@app.route('/acercade', methods=['GET'])
def acerca_de():
    data = {
        'acerca_de': {
            'curso': 'ITI-321 Programación II',
            'estudiantes': ['Melanie Rodriguez Parrales', 'Nancy Mendez'],
            'profesor': 'Jorge Ruiz (york)',
            'periodo': '3-2025'
        }
    }
    return jsonify(data), 200

@app.route('/articulos', methods=['GET'])
def listar_articulos():
    try:
        conex = contextDB()
        datos = conex.articulo.find().sort('fecha', -1)

        lista = []
        for collect in datos:
            lista.append({
                'id': collect['_id'],
                'titulo': collect['titulo'],
                'descripcion': collect['descripcion'],
                'cuerpo': collect['cuerpo'],
                'autor': collect['autor'],
                'fecha': collect['fecha'],
                'comentarios': collect['comentarios']
            })
    except Exception as expc:
        print(expc)
        abort(500)
    return jsonify({'articulos': lista}), 200


if __name__ == '__main__':
    HOST = '0.0.0.0'
    PORT = 5000
    app.run(host=HOST, port=PORT, debug=True)


if __name__ == '__main__':
    HOST = '0.0.0.0'
    PORT = 5000
    app.run(host=HOST, port=PORT, debug=True)