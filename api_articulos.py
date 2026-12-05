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



@app.route('/articulos', methods=['POST'])
def crear_articulo():
    if not request.json or \
            not 'titulo' in request.json or \
            not 'descripcion' in request.json or \
            not 'cuerpo' in request.json or \
            not 'autor' in request.json:
        abort(400)

    if request.json['titulo'] == '' or \
            request.json['descripcion'] == '' or \
            request.json['cuerpo'] == '' or \
            request.json['autor'] == '':
        abort(400)

    doc = {
        '_id': token(),
        'titulo': request.json['titulo'],
        'descripcion': request.json['descripcion'],
        'cuerpo': request.json['cuerpo'],
        'autor': request.json['autor'],
        'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'comentarios': []
    }

    try:
        conex = contextDB()
        conex.articulo.insert_one(doc)
    except Exception as expc:
        print(expc)
        abort(500)

    return jsonify({'articulo': doc}), 201


@app.route('/articulos/<string:id>', methods=['GET'])
def obtener_articulo(id):
    try:
        conex = contextDB()
        articulo = conex.articulo.find_one({'_id': id})
    except Exception as expc:
        print(expc)
        abort(500)

    if articulo is None:
        abort(404)

    return jsonify({'articulo': {
        'id': articulo['_id'],
        'titulo': articulo['titulo'],
        'descripcion': articulo['descripcion'],
        'cuerpo': articulo['cuerpo'],
        'autor': articulo['autor'],
        'fecha': articulo['fecha'],
        'comentarios': articulo['comentarios']
    }}), 200


@app.route('/articulos/<string:id>', methods=['DELETE'])
def borrar_articulo(id):
    try:
        conex = contextDB()
        articulo = conex.articulo.find_one({'_id': id})
    except Exception as expc:
        print(expc)
        abort(500)

    if articulo is None:
        abort(404)

    try:
        conex.articulo.delete_one({'_id': id})
    except Exception as expc:
        print(expc)
        abort(500)

    return jsonify({'deleted': True}), 200


@app.route('/articulos/<string:id>', methods=['PUT'])
def modificar_cuerpo(id):
    if not request.json or \
            not 'cuerpo' in request.json or \
            request.json['cuerpo'] == '':
        abort(400)

    try:
        conex = contextDB()
        articulo = conex.articulo.find_one({'_id': id})
    except Exception as expc:
        print(expc)
        abort(500)

    if articulo is None:
        abort(404)

    try:
        conex.articulo.update_one({'_id': id},
                                  {'$set': {'cuerpo': request.json['cuerpo']}})
    except Exception as expc:
        print(expc)
        abort(500)

    return jsonify({'modified': True}), 200


@app.route('/articulos/<string:id>/comentarios', methods=['POST'])
def agregar_comentario(id):
    if not request.json or \
            not 'comentario' in request.json or \
            not 'autor' in request.json:
        abort(400)

    if request.json['comentario'] == '' or \
            request.json['autor'] == '':
        abort(400)

    try:
        conex = contextDB()
        articulo = conex.articulo.find_one({'_id': id})
    except Exception as expc:
        print(expc)
        abort(500)

    if articulo is None:
        abort(404)

    nuevo = {
        'comentario': request.json['comentario'],
        'autor': request.json['autor'],
        'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    try:
        conex.articulo.update_one({'_id': id},
                                  {'$push': {'comentarios': nuevo}})
    except Exception as expc:
        print(expc)
        abort(500)

    return jsonify({'comentario': nuevo}), 201

if __name__ == '__main__':
    HOST = '0.0.0.0'
    PORT = 5000
    app.run(host=HOST, port=PORT, debug=True)
