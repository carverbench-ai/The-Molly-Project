from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from routes import bp
import os

app = Flask(__name__, static_folder='../frontend/build', static_url_path='')
CORS(app)

# Register API routes
app.register_blueprint(bp)

# Serve static files
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')

# Health check
@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'app': 'Image Editing AI'})

# iOS-specific endpoints for deep linking
@app.route('/api/share-info', methods=['GET'])
def share_info():
    """Get metadata for shared images"""
    image_id = request.args.get('id', '')
    return jsonify({
        'id': image_id,
        'title': 'Image Editing AI',
        'url': f'{request.host_url}?image={image_id}'
    })

@app.route('/.well-known/apple-app-site-association', methods=['GET'])
def apple_app_association():
    """Apple App Site Association for universal links"""
    return jsonify({
        'applinks': {
            'apps': [],
            'details': [
                {
                    'appID': 'apps.example.com',
                    'paths': ['/*']
                }
            ]
        },
        'webcredentials': {
            'apps': ['apps.example.com']
        }
    })

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
