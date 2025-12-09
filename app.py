# app.py - Layanan Berbagi Berkas Profesional Final (Optimasi Render)
import os
from flask import Flask, request, redirect, url_for, send_from_directory, render_template, abort
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime

# Konfigurasi Aplikasi
UPLOAD_FOLDER = 'uploads' 
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp4', 'mov', 'wmv', 'webm', 'gif', 'zip', 'doc', 'docx', 'xlsx', 'pptx', 'pdf'} 

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# GANTI KUNCI RAHASIA INI DENGAN NILAI ACAK DARI ENVIRONMENT VARIABLES RENDER
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'kunci_rahasia_lokal_saja') 
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # Batas ukuran file 100MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# [Fungsi helper lainnya (allowed_file, get_file_type, format_file_size) tetap sama]

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    if ext in ['jpg', 'jpeg', 'png', 'gif']:
        return 'image'
    elif ext in ['mp4', 'mov', 'avi', 'webm', 'wmv']:
        return 'video'
    else:
        return 'other'

def format_file_size(size_bytes):
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
    i = 0
    while size_bytes >= 1024 and i < len(size_name) - 1:
        size_bytes /= 1024
        i += 1
    return f"{size_bytes:.2f} {size_name[i]}"

# [Routing untuk index, public_view, file_resource, download_file, dll. tetap sama]

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename_base = secure_filename(file.filename)
            unique_name = str(uuid.uuid4())
            extension = filename_base.rsplit('.', 1)[1].lower()
            final_filename = f"{unique_name}.{extension}"
            
            try:
                # Catatan: File ini bersifat sementara di Render Free Tier!
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], final_filename))
            except Exception:
                return render_template('index.html', error_message="Gagal mengunggah file. Ukuran file mungkin terlalu besar.")

            share_link = url_for('public_view', filename=final_filename, _external=True)
            
            return render_template('index.html', share_link=share_link)
            
    return render_template('index.html')

@app.route('/view/<filename>')
def public_view(filename):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        abort(404)
        
    file_type = get_file_type(filename)
    
    file_info = {
        'name': filename,
        'size': format_file_size(os.path.getsize(file_path)),
        'uploaded_at': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%d %B %Y %H:%M'),
        'file_type': file_type,
        'resource_url': url_for('file_resource', filename=filename),
        'download_url': url_for('download_file', filename=filename)
    }

    if file_type in ['image', 'video']:
        return render_template('media_view.html', file_info=file_info)
    else:
        return render_template('download.html', file_info=file_info)

@app.route('/resource/<filename>')
def file_resource(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except FileNotFoundError:
        abort(404)

@app.route('/download-file/<filename>')
def download_file(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    except FileNotFoundError:
        abort(404)
        
@app.route('/tentang-kami')
def about():
    return render_template('about.html')

@app.route('/bantuan')
def support():
    return render_template('support.html')

@app.route('/kebijakan-privasi')
def privacy():
    return render_template('privacy.html') 

@app.route('/faq')
def faq():
    return render_template('faq.html')

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# Jalankan server lokal hanya jika tidak di lingkungan Gunicorn/Render
if __name__ == '__main__':
    app.run(debug=True)