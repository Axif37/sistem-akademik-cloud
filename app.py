from flask import Flask, render_template, request, redirect, session
import pymysql
from config import *
import os
from flask import send_file

app = Flask(__name__)
app.secret_key = "akademik_secret"


def get_connection():
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        port=MYSQL_PORT,
        cursorclass=pymysql.cursors.DictCursor
    )

# ==========================
# BACKUP DATABASE
# ==========================

@app.route('/backup')
def backup():

    if 'login' not in session:
        return redirect('/')

    backup_file = 'backup.sql'

    command = (
        "mysqldump -u root "
        "sistem_akademik > backup.sql"
    )

    os.system(command)

    return send_file(
        backup_file,
        as_attachment=True
    )

# ==========================
# LOGIN
# ==========================
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cur = conn.cursor()

        sql = "SELECT * FROM users WHERE username=%s AND password=%s"
        cur.execute(sql, (username, password))

        user = cur.fetchone()

        conn.close()

        if user:
            session['login'] = True
            session['username'] = user['username']
            return redirect('/dashboard')
        else:
            return render_template(
                'login.html',
                error='Username atau Password Salah'
            )

    return render_template('login.html')


# ==========================
# DASHBOARD
# ==========================

@app.route('/dashboard')
def dashboard():

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) as total FROM mahasiswa")
    mahasiswa = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) as total FROM matakuliah")
    matakuliah = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) as total FROM nilai")
    nilai = cur.fetchone()['total']

    conn.close()

    return render_template(
        'dashboard.html',
        mahasiswa=mahasiswa,
        matakuliah=matakuliah,
        nilai=nilai,
        username=session['username']
    )

@app.route('/mahasiswa')
def mahasiswa():

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM mahasiswa")
    data = cur.fetchall()

    conn.close()

    return render_template(
        'mahasiswa.html',
        mahasiswa=data
    )

@app.route('/tambah_mahasiswa', methods=['GET', 'POST'])
def tambah_mahasiswa():

    if 'login' not in session:
        return redirect('/')

    if request.method == 'POST':

        nim = request.form['nim']
        nama = request.form['nama']
        jurusan = request.form['jurusan']
        semester = request.form['semester']

        conn = get_connection()
        cur = conn.cursor()

        sql = """
        INSERT INTO mahasiswa
        (nim,nama,jurusan,semester)
        VALUES (%s,%s,%s,%s)
        """

        cur.execute(
            sql,
            (nim,nama,jurusan,semester)
        )

        conn.commit()
        conn.close()

        return redirect('/mahasiswa')

    return render_template('tambah_mahasiswa.html')

@app.route('/hapus_mahasiswa/<int:id>')
def hapus_mahasiswa(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM mahasiswa WHERE id=%s",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/mahasiswa')

@app.route('/edit_mahasiswa/<int:id>', methods=['GET', 'POST'])
def edit_mahasiswa(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    if request.method == 'POST':

        nim = request.form['nim']
        nama = request.form['nama']
        jurusan = request.form['jurusan']
        semester = request.form['semester']

        sql = """
        UPDATE mahasiswa
        SET nim=%s,
            nama=%s,
            jurusan=%s,
            semester=%s
        WHERE id=%s
        """

        cur.execute(
            sql,
            (nim, nama, jurusan, semester, id)
        )

        conn.commit()
        conn.close()

        return redirect('/mahasiswa')

    cur.execute(
        "SELECT * FROM mahasiswa WHERE id=%s",
        (id,)
    )

    mahasiswa = cur.fetchone()

    conn.close()

    return render_template(
        'edit_mahasiswa.html',
        mahasiswa=mahasiswa
    )

#==========================
# MATA KULIAH
# ==========================

@app.route('/matakuliah')
def matakuliah():

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM matakuliah")
    data = cur.fetchall()

    conn.close()

    return render_template(
        'matakuliah.html',
        matakuliah=data
    )

@app.route('/tambah_matakuliah', methods=['GET', 'POST'])
def tambah_matakuliah():

    if 'login' not in session:
        return redirect('/')

    if request.method == 'POST':

        kode_mk = request.form['kode_mk']
        nama_mk = request.form['nama_mk']
        sks = request.form['sks']

        conn = get_connection()
        cur = conn.cursor()

        sql = """
        INSERT INTO matakuliah
        (kode_mk,nama_mk,sks)
        VALUES (%s,%s,%s)
        """

        cur.execute(
            sql,
            (kode_mk, nama_mk, sks)
        )

        conn.commit()
        conn.close()

        return redirect('/matakuliah')

    return render_template('tambah_mk.html')

@app.route('/hapus_matakuliah/<int:id>')
def hapus_matakuliah(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM matakuliah WHERE id=%s",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/matakuliah')

@app.route('/edit_matakuliah/<int:id>', methods=['GET', 'POST'])
def edit_matakuliah(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    if request.method == 'POST':

        kode_mk = request.form['kode_mk']
        nama_mk = request.form['nama_mk']
        sks = request.form['sks']

        sql = """
        UPDATE matakuliah
        SET kode_mk=%s,
            nama_mk=%s,
            sks=%s
        WHERE id=%s
        """

        cur.execute(
            sql,
            (kode_mk, nama_mk, sks, id)
        )

        conn.commit()
        conn.close()

        return redirect('/matakuliah')

    cur.execute(
        "SELECT * FROM matakuliah WHERE id=%s",
        (id,)
    )

    matakuliah = cur.fetchone()

    conn.close()

    return render_template(
        'edit_matakuliah.html',
        matakuliah=matakuliah
    )

# ==========================
# NILAI
# ==========================
@app.route('/nilai')
def nilai():

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    sql = """
    SELECT
        nilai.id,
        mahasiswa.nama,
        matakuliah.nama_mk,
        nilai.nilai

    FROM nilai

    JOIN mahasiswa
    ON nilai.mahasiswa_id = mahasiswa.id

    JOIN matakuliah
    ON nilai.matakuliah_id = matakuliah.id
    """

    cur.execute(sql)
    data = cur.fetchall()

    conn.close()

    return render_template(
        'nilai.html',
        nilai=data
    )

@app.route('/tambah_nilai', methods=['GET', 'POST'])
def tambah_nilai():

    if 'login' not in session:
        return redirect('/')

    if request.method == 'POST':

        mahasiswa_id = request.form['mahasiswa_id']
        matakuliah_id = request.form['matakuliah_id']
        nilai = request.form['nilai']

        conn = get_connection()
        cur = conn.cursor()

        sql = """
        INSERT INTO nilai
        (mahasiswa_id,matakuliah_id,nilai)
        VALUES (%s,%s,%s)
        """

        cur.execute(
            sql,
            (mahasiswa_id, matakuliah_id, nilai)
        )

        conn.commit()
        conn.close()

        return redirect('/nilai')

    return render_template('tambah_nilai.html')

@app.route('/hapus_nilai/<int:id>')
def hapus_nilai(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM nilai WHERE id=%s",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/nilai')

@app.route('/edit_nilai/<int:id>', methods=['GET', 'POST'])
def edit_nilai(id):

    if 'login' not in session:
        return redirect('/')

    conn = get_connection()
    cur = conn.cursor()

    if request.method == 'POST':

        mahasiswa_id = request.form['mahasiswa_id']
        matakuliah_id = request.form['matakuliah_id']
        nilai = request.form['nilai']

        sql = """
        UPDATE nilai
        SET mahasiswa_id=%s,
            matakuliah_id=%s,
            nilai=%s
        WHERE id=%s
        """

        cur.execute(
            sql,
            (mahasiswa_id, matakuliah_id, nilai, id)
        )

        conn.commit()
        conn.close()

        return redirect('/nilai')

    cur.execute(
        "SELECT * FROM nilai WHERE id=%s",
        (id,)
    )

    nilai = cur.fetchone()

    conn.close()

    return render_template(
        'edit_nilai.html',
        nilai=nilai
    )

# ==========================
# LOGOUT
# ==========================

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)