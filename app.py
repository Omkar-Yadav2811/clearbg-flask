import os
from rembg import remove
from PIL import Image
from werkzeug.utils import secure_filename
from flask import Flask, request, render_template

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = "secret key"


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def remove_background(input_path, output_path):
    input_image = Image.open(input_path)
    output_image = remove(input_image)
    output_image.save(output_path, 'PNG')


@app.route('/')
def home():
    return render_template("home.html")


@app.route('/remback', methods=['POST'])
def remback():
    file = request.files['file']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        rembg_img_name = filename.rsplit('.', 1)[0] + "_rembg.png"
        rembg_img_path = os.path.join(app.config['UPLOAD_FOLDER'], rembg_img_name)
        try:
            remove_background(file_path, rembg_img_path)
            return render_template("home.html", org_img_name=filename, rembg_img_name=rembg_img_name)
        except Exception as e:
            return f"An error occurred: {e}"
    return "Invalid file or file type."


if __name__ == '__main__':
    app.run(debug=True)
