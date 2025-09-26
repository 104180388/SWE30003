# controllers/auth_controller.py
from flask import Blueprint, request, jsonify
from services.auth_service import AuthService

auth_blueprint = Blueprint('auth', __name__)

def create_auth_controller(auth_service):
    @auth_blueprint.route('/login', methods=['POST', 'OPTIONS'])
    def login():
        
        if request.method == "OPTIONS":
            return "", 200
        
        auth = request.authorization
        if not auth:
            return jsonify({"message": "Missing credentials"}), 401
        
        result = auth_service.authenticate(auth.username, auth.password)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "Invalid credentials"}), 401
        
    @auth_blueprint.route('/register', methods=['POST', 'OPTIONS'])
    def register():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        username = data.get("username")
        password = data.get("password")
        role = data.get("role")
        balance = data.get("balance") if data.get("balance") else 0
        
        if not username or not password:
            return jsonify({"message": "Missing username or password"}), 400
        
        if not role:
            return jsonify({"message": "Invalid role"}), 400
        
        if role == "driver":
            location = data.get("location")
            license_plate = data.get("license_plate")
    
            if role == "driver" and (not location or not license_plate):
                return jsonify({"message": "Missing location or license_plate"}), 400
            
            if location and (location.get("lat") is None or location.get("lon") is None):
                return jsonify({"message": "Location missing lat or lon"}), 400
            elif location and type(location['lat']) != float and type(location['lon']) != float:
                return jsonify({"message": "Invalid location"}), 400
            
        result = auth_service.register(username, password, role, balance) if role == "customer" \
            else auth_service.register(username,password,role,balance,location,license_plate)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "Username already exists"}), 400

    return auth_blueprint

