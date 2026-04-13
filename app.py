from flask import Flask, render_template, request, redirect
import os
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gallery.db'
db = SQLAlchemy(app)

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100), unique=True)
    count = db.Column(db.Integer, default=0)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

likes = {}
@app.route('/like/<filename>')
def like(filename):
    data = Like.query.filter_by(filename=filename).first()

    if data:
        data.count += 1
    else:
        data = Like(filename=filename, count=1)
        db.session.add(data)

    db.session.commit()
    return redirect('/')

# Home page
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        file = request.files['image']
        if file:
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))

    images = os.listdir(app.config['UPLOAD_FOLDER'])

    likes_data = Like.query.all()

    likes = {}
    for l in likes_data:
        likes[l.filename] = l.count

    return render_template('index.html', images=images, likes=likes)


@app.route('/delete/<filename>')
def delete(filename):
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if os.path.exists(path):
        os.remove(path)

    return redirect('/')



@app.route('/dashboard')
def dashboard():

    images = os.listdir(app.config['UPLOAD_FOLDER'])
    total_images = len(images)

    likes_data = Like.query.all()

    total_likes = sum([l.count for l in likes_data])

    # Top liked image
    top_image = None
    max_likes = 0

    for l in likes_data:
        if l.count > max_likes:
            max_likes = l.count
            top_image = l.filename

    return render_template('dashboard.html',
                           total_images=total_images,
                           total_likes=total_likes,
                           top_image=top_image,
                           max_likes=max_likes)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)