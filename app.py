from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import os

app = Flask(__name__)

# In-memory storage for notes
notes = [
    {"id": 1, "title": "First Note", "content": "Welcome to NoteNet!", "pdf": None}
]

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"pdf"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# -------------------- Routes --------------------

@app.route("/")
def index():
    query = request.args.get("q", "")
    if query:
        filtered = [n for n in notes if query.lower() in n["title"].lower() or query.lower() in n["content"].lower()]
        return render_template("index.html", notes=filtered, query=query)
    return render_template("index.html", notes=notes, query="")

@app.route("/note/<int:note_id>")
def note_page(note_id):
    note_item = next((n for n in notes if n["id"] == note_id), None)
    if not note_item:
        return "Note not found", 404
    return render_template("note.html", note=note_item)

@app.route("/new", methods=["GET", "POST"])
def new_note():
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        pdf_file = request.files.get("pdf")
        pdf_filename = None

        if pdf_file and pdf_file.filename != "" and allowed_file(pdf_file.filename):
            pdf_filename = pdf_file.filename
            pdf_file.save(os.path.join(app.config["UPLOAD_FOLDER"], pdf_filename))

        new_id = max(n["id"] for n in notes) + 1 if notes else 1
        notes.append({"id": new_id, "title": title, "content": content, "pdf": pdf_filename})
        return redirect(url_for("index"))
    return render_template("new_note.html")

@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
def edit_note(note_id):
    note = next((n for n in notes if n["id"] == note_id), None)
    if not note:
        return "Note not found", 404
    if request.method == "POST":
        note["title"] = request.form.get("title")
        note["content"] = request.form.get("content")
        pdf_file = request.files.get("pdf")
        if pdf_file and pdf_file.filename != "" and allowed_file(pdf_file.filename):
            pdf_filename = pdf_file.filename
            pdf_file.save(os.path.join(app.config["UPLOAD_FOLDER"], pdf_filename))
            note["pdf"] = pdf_filename
        return redirect(url_for("note_page", note_id=note_id))
    return render_template("edit_note.html", note=note)

@app.route("/delete/<int:note_id>")
def delete_note(note_id):
    global notes
    notes = [n for n in notes if n["id"] != note_id]
    return redirect(url_for("index"))

@app.route("/uploads/<filename>")
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
