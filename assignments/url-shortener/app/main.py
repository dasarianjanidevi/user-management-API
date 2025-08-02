from flask import Flask, jsonify, request, redirect
from app.models.url import URLModel, init_db
from app.utils.url_utils import validate_url, generate_short_code

app = Flask(__name__)
init_db()  # Initialize database

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """Shorten URL endpoint."""
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "URL is required"}), 400
        
    url = data['url']
    if not validate_url(url):
        return jsonify({"error": "Invalid URL format"}), 400
        
    # Generate unique short code
    while True:
        short_code = generate_short_code()
        if not URLModel.get_by_code(short_code):
            break
            
    url_data = URLModel.create_url(short_code, url)
    
    return jsonify({
        "short_code": short_code,
        "short_url": f"{request.host_url}{short_code}",
        "original_url": url,
        "created_at": url_data['created_at']
    }), 201

@app.route('/<short_code>')
def redirect_url(short_code):
    """Redirect to original URL."""
    url_data = URLModel.get_by_code(short_code)
    if url_data:
        return redirect(url_data['original_url'])
    return jsonify({"error": "URL not found"}), 404

@app.route('/api/stats/<short_code>')
def get_url_stats(short_code):
    """Get URL statistics."""
    url_data = URLModel.get_stats(short_code)
    if url_data:
        return jsonify({
            "url": url_data['original_url'],
            "clicks": url_data['clicks'],
            "created_at": url_data['created_at']
        })
    return jsonify({"error": "URL not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)