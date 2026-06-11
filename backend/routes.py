from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import base64
import io
from PIL import Image
import os

bp = Blueprint('api', __name__, url_prefix='/api')

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def base64_to_image(data_url):
    """Convert base64 data URL to PIL Image"""
    try:
        # Remove data:image/png;base64, prefix
        base64_str = data_url.split(',')[1]
        image_data = base64.b64decode(base64_str)
        image = Image.open(io.BytesIO(image_data))
        return image
    except Exception as e:
        return None

def image_to_base64(image):
    """Convert PIL Image to base64 data URL"""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

@bp.route('/upload', methods=['POST'])
def upload_image():
    """Handle file uploads from iOS Files app"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Convert to base64 for easier handling
        with open(filepath, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode()
            data_url = f"data:image/png;base64,{image_data}"
        
        return jsonify({
            'success': True,
            'image': data_url,
            'filename': filename
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/generate', methods=['POST'])
def generate_image():
    """Generate image from text prompt"""
    try:
        data = request.json
        prompt = data.get('prompt', '')
        
        if not prompt:
            return jsonify({'error': 'Prompt required'}), 400
        
        # Placeholder: Replace with actual image generation model (DALL-E, Stable Diffusion, etc.)
        from PIL import Image, ImageDraw
        
        # Create a simple placeholder image
        img = Image.new('RGB', (512, 512), color='#1a1a1a')
        draw = ImageDraw.Draw(img)
        draw.text((10, 10), f"Generated: {prompt[:50]}", fill='#dc143c')
        
        image_data = image_to_base64(img)
        
        return jsonify({
            'success': True,
            'image': image_data,
            'prompt': prompt
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/ai-edit', methods=['POST'])
def ai_edit():
    """Apply AI-powered edits to an image"""
    try:
        data = request.json
        image_data = data.get('image', '')
        prompt = data.get('prompt', '')
        tool = data.get('tool', 'paint')
        
        if not image_data or not prompt:
            return jsonify({'error': 'Image and prompt required'}), 400
        
        # Convert base64 to PIL Image
        image = base64_to_image(image_data)
        if image is None:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Placeholder: Replace with actual AI editing model
        # This would integrate with models like Instruct-Pix2Pix, ControlNet, etc.
        
        # For now, just apply some basic filters
        if tool == 'remove':
            image = image.filter(Image.SMOOTH)
        elif tool == 'replace':
            # Apply color adjustment
            from PIL import ImageEnhance
            enhancer = ImageEnhance.Color(image)
            image = enhancer.enhance(1.2)
        
        image_data = image_to_base64(image)
        
        return jsonify({
            'success': True,
            'image': image_data,
            'tool': tool,
            'prompt': prompt
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/manual-edit', methods=['POST'])
def manual_edit():
    """Handle manual editing operations"""
    try:
        data = request.json
        image_data = data.get('image', '')
        operations = data.get('operations', [])
        
        if not image_data:
            return jsonify({'error': 'Image data required'}), 400
        
        image = base64_to_image(image_data)
        if image is None:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Apply operations (this would be extended with actual drawing logic)
        # For now, just return the image as-is
        
        image_data = image_to_base64(image)
        
        return jsonify({
            'success': True,
            'image': image_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'Image Editing API'})
