from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# 세션용 키 (적당히 바꿔도 됨)
app.secret_key = "super_secret_key_change_this"

# 업로드 폴더 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 비밀번호 → 이름 매핑
PASSWORD_MAP = {
    "Philia12": "장준호",
    "Woojin12": "장우진",
    "beoztle12": "이병주",
}


@app.route("/", methods=["GET", "POST"])
def login():
    # 이미 로그인 돼 있으면 바로 환영 화면으로
    if "display_name" in session:
        return redirect(url_for("welcome"))

    error = None

    if request.method == "POST":
        password = request.form.get("password", "").strip()

        if password in PASSWORD_MAP:
            session["display_name"] = PASSWORD_MAP[password]
            return redirect(url_for("welcome"))
        else:
            error = "암호가 올바르지 않습니다."

    return render_template("login.html", error=error)


@app.route("/welcome")
def welcome():
    if "display_name" not in session:
        return redirect(url_for("login"))

    display_name = session["display_name"]
    return render_template("welcome.html", display_name=display_name)


@app.route("/shuttle", methods=["GET"])
def shuttle():
    if "display_name" not in session:
        return redirect(url_for("login"))

    display_name = session["display_name"]

    # 업로드된 파일 리스트
    files = []
    for fname in os.listdir(UPLOAD_FOLDER):
        fpath = os.path.join(UPLOAD_FOLDER, fname)
        if os.path.isfile(fpath):
            files.append(fname)

    return render_template("shuttle.html", display_name=display_name, files=files)


@app.route("/upload", methods=["POST"])
def upload_file():
    if "display_name" not in session:
        return redirect(url_for("login"))

    if "file" not in request.files:
        return redirect(url_for("shuttle"))

    file = request.files["file"]

    if file.filename == "":
        return redirect(url_for("shuttle"))

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)

    return redirect(url_for("shuttle"))


@app.route("/download/<path:filename>")
def download_file(filename):
    if "display_name" not in session:
        return redirect(url_for("login"))

    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


@app.route("/logout")
def logout():
    session.pop("display_name", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
