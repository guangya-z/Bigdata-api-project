from flask import Flask, request, jsonify
import logging
from services.character_service import CharacterService
from utils.logger import setup_logger

# configure logger
setup_logger()
logger = logging.getLogger(__name__)

app = Flask(__name__)

# initialize character service
character_service = CharacterService('data/friends_data.csv')

@app.route('/characters', methods=['GET'])
def get_characters():
    # abtain paginated list of characters
    try:
        # abtain query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Parameter Validation
        if page < 1:
            return jsonify({"error": "The page number must be greater than 0."}), 400
        if per_page < 1 or per_page > 100:
            return jsonify({"error": "The number of items per page must be between 1 and 100."}), 400
        
        result = character_service.get_characters(page, per_page)
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"GET /characters error: {e}")
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/characters/search', methods=['GET'])
def search_characters():
    # search characters
    try:
        first_name = request.args.get('first_name', None)
        last_name = request.args.get('last_name', None)
        
        # at least one search criterion is required
        if not first_name and not last_name:
            return jsonify({"error": "Please provide the first_name or last_name parameter"}), 400
        
        result = character_service.search_characters(first_name, last_name)
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"GET /characters/search error: {e}")
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/characters/<int:character_id>', methods=['GET'])
def get_character(character_id):
    # abtain character
    try:
        character = character_service.get_character_by_id(character_id)
        if not character:
            return jsonify({"error": f"character ID {character_id} doesn't exist"}), 404
        
        return jsonify({"data": character}), 200
        
    except Exception as e:
        logger.error(f"GET /characters/{character_id} error: {e}")
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/characters/<int:character_id>', methods=['PUT'])
def update_character(character_id):
    # update character information
    try:
        # abtain update data
        update_data = request.get_json()
        
        if not update_data:
            return jsonify({"error": "The request body must contain JSON data"}), 400
        
        # check character existence
        existing_character = character_service.get_character_by_id(character_id)
        if not existing_character:
            return jsonify({"error": f"character ID {character_id} does't exist"}), 404
        
        # execute update
        success = character_service.update_character(character_id, update_data)
        
        if success:
            updated_character = character_service.get_character_by_id(character_id)
            return jsonify({
                "message": "update successful",
                "data": updated_character
            }), 200
        else:
            return jsonify({"error": "update failed"}), 500
            
    except Exception as e:
        logger.error(f"PUT /characters/{character_id} error: {e}")
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/characters/<int:character_id>', methods=['DELETE'])
def delete_character(character_id):
    # " delete character
    try:
        # check character existence
        existing_character = character_service.get_character_by_id(character_id)
        if not existing_character:
            return jsonify({"error": f"character ID {character_id} doesn't exsit"}), 404
        
        # execute deletion
        success = character_service.delete_character(character_id)
        
        if success:
            return jsonify({
                "message": f"character ID {character_id} deleted successfully"
            }), 200
        else:
            return jsonify({"error": "Failed to delete"}), 500
            
    except Exception as e:
        logger.error(f"DELETE /characters/{character_id} error: {e}")
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/health', methods=['GET'])
def health_check():
    # check service health
    return jsonify({"status": "healthy", "message": "Friends API is running"}), 200

# error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "The endpoint does not exist"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "The method is not permitted"}), 405

if __name__ == '__main__':
    logger.info("Launch the Friends API service...")
    app.run(debug=True, host='0.0.0.0', port=5000)