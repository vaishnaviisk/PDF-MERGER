from flask import Flask, render_template, request, send_file, after_this_request
import os
import uuid
from PyPDF2 import PdfMerger
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/merge', methods=['POST'])
def merge_pdfs():
    if 'files[]' not in request.files:
        return 'No files uploaded', 400
    
    files = request.files.getlist('files[]')
    if not files or files[0].filename == '':
        return 'No files selected', 400

    merger = PdfMerger()
    saved_file_paths = []

    try:
        # Save and append PDFs
        for file in files:
            if file and file.filename.endswith('.pdf'):
                unique_name = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
                file.save(filepath)
                merger.append(filepath)
                saved_file_paths.append(filepath)
            else:
                return 'All files must be PDFs!', 400

        merged_filename = f"merged_{uuid.uuid4().hex}.pdf"
        merged_path = os.path.join(app.config['UPLOAD_FOLDER'], merged_filename)
        merger.write(merged_path)
    except Exception as e:
        return f'Merge failed: {str(e)}', 500
    finally:
        merger.close()

    @after_this_request
    def cleanup(response):
        for path in saved_file_paths:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass  # optional: log cleanup problem
        try:
            if os.path.exists(merged_path):
                os.remove(merged_path)
        except Exception:
            pass
        return response

    return send_file(merged_path, as_attachment=True, download_name='merged.pdf')

if __name__ == '__main__':
    app.run(debug=True)
