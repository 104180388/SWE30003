from flask import Blueprint, request, jsonify

rides_blueprint = Blueprint('rides', __name__)

def create_rides_controller(rides_service):
    
    @rides_blueprint.route('/ride/cancel', methods=["PUT", "OPTIONS"])
    def cancel_ride():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        ride_id = data.get("ride_id")
        cancel_reason = data.get("cancel_reason") if data.get("cancel_reason") else "cancelled by customer"
        
        if not ride_id:
            return jsonify({"message": "Missing ride_id"}), 400
        
        result = rides_service.cancel_ride(ride_id, cancel_reason)
        
        if not result:
            return jsonify({"message": "Invalid ride_id"}), 400
        
        return jsonify(result)
    
    @rides_blueprint.route('/ride/requests', methods=["GET"])
    def get_ride_requests():
        result = rides_service.get_ride_requests()
        
        if not result:
            return jsonify({"message": "No ride requests"}), 400
        
        return jsonify(result)
    
    @rides_blueprint.route('/ride/complete', methods=["PUT", "OPTIONS"])
    def complete_ride():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        ride_id = data.get("ride_id")
        
        if not ride_id:
            return jsonify({"message": "Missing ride_id"}), 400
        
        result = rides_service.complete_ride(ride_id)
        
        if not result:
            return jsonify({"message": "Invalid ride_id"}), 400
        
        return jsonify(result)
    
    @rides_blueprint.route('/ride/pickup', methods=["PUT", "OPTIONS"])
    def pickup_customer():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        ride_id = data.get("ride_id")
        
        if not ride_id:
            return jsonify({"message": "Missing ride_id"}), 400
        
        result = rides_service.pickup_customer(ride_id)
        
        if not result:
            return jsonify({"message": "Invalid ride_id"}), 400
        
        return jsonify(result)
        
    
    @rides_blueprint.route('/ride/accept', methods=["PUT", "OPTIONS"])
    def accept_ride():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        ride_id = data.get("ride_id")
        driver_id = data.get("driver_id")
        
        if not ride_id or not driver_id:
            return jsonify({"message": "Missing ride_id or driver_id"}), 400
        
        result = rides_service.accept_ride(ride_id, driver_id)
        
        if not result:
            return jsonify({"message": "Invalid ride_id or driver_id"}), 400
        
        return jsonify(result)
    
    @rides_blueprint.route('/ride/request', methods=['POST', 'OPTIONS'])
    def request_ride():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        customer_id = data.get("customer_id")
        source = data.get("source")
        destination = data.get("destination")
        price = data.get("price")
        distance = data.get("distance")
        
        if not customer_id or not source or not destination:
            return jsonify({"message": "Missing customer_id, source or destination"}), 400
        
        result = rides_service.request_ride(customer_id, source, destination, price, distance)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "No available drivers"}), 400
        
        
    @rides_blueprint.route('/ride/route', methods=['GET'])        
    def get_route_info():
        source = request.args.get("source")
        destination = request.args.get("destination")
        
        if not source or not destination:
            return jsonify({"message": "Missing source or destination"}), 400
        
        result = rides_service.get_route_info(source, destination)
        
        return jsonify(result)

    @rides_blueprint.route('/ride/status', methods=["GET"])
    def get_ride_status():
        ride_id = request.args.get("ride_id")
        
        if not ride_id:
            return jsonify({"message": "Missing ride_id"}), 400
        
        result = rides_service.get_ride_status(ride_id)
        
        if not result:
            return jsonify({"message": "Invalid ride_id"}), 400
        
        return jsonify(result)

    return rides_blueprint

