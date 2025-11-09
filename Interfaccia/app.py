import os
from flask import Flask, render_template, request, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import platform
import subprocess
import threading
import webbrowser
import time
import uuid  # Aggiunto per generare nomi unici
from werkzeug.utils import secure_filename  # Aggiunto per sicurezza nomi file
from emg_processor import process_emg_file

# ------------------- CONFIGURAZIONE APP -------------------

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['GRAPHS_FOLDER'] = 'static/graphs'

db = SQLAlchemy(app)

# ------------------- MODELLI -------------------

class Paziente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cognome = db.Column(db.String(100), nullable=False)
    data_nascita = db.Column(db.String(20))
    indirizzo = db.Column(db.String(200))

class FileEsercizio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_file = db.Column(db.String(200))  # Nome originale visualizzato
    nome_file_disco = db.Column(db.String(200))  # Nome effettivo su disco con UUID
    tipo_esercizio = db.Column(db.String(100))
    data_caricamento = db.Column(db.DateTime, default=datetime.now)  # Cambiato da utcnow a now
    paziente_id = db.Column(db.Integer, db.ForeignKey('paziente.id'))
    grafico_path = db.Column(db.String(200))  # Path relativo del grafico

# ------------------- ROUTE -------------------

@app.route('/')
def index():
    pazienti = Paziente.query.all()
    return render_template('index.html', pazienti=pazienti)

@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        nome = request.form['nome']
        cognome = request.form['cognome']
        data_nascita = request.form['data_nascita']
        indirizzo = request.form['indirizzo']

        nuovo = Paziente(nome=nome, cognome=cognome, data_nascita=data_nascita, indirizzo=indirizzo)
        db.session.add(nuovo)
        db.session.commit()

        return redirect(url_for('index'))
    return render_template('add_patient.html')

@app.route('/patient/<int:paziente_id>', methods=['GET', 'POST'])
def patient_detail(paziente_id):
    paziente = Paziente.query.get_or_404(paziente_id)
    files = FileEsercizio.query.filter_by(paziente_id=paziente_id).all()

    if request.method == 'POST':
        tipo_esercizio = request.form['tipo_esercizio']
        file = request.files['file']
        if file:
            # Nome originale del file
            original_filename = secure_filename(file.filename)
            
            # Genera nome univoco per il disco
            file_extension = os.path.splitext(original_filename)[1]
            unique_filename = f"{uuid.uuid4().hex}{file_extension}"
            
            # Salva il file con nome univoco
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(file_path)
            
            # Genera nome univoco per il grafico
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')  # Cambiato da utcnow a now
            graph_filename = f"graph_{paziente_id}_{timestamp}.png"
            graph_path = os.path.join(app.config['GRAPHS_FOLDER'], graph_filename)
            
            # Processa il file EMG e genera il grafico
            success = process_emg_file(file_path, graph_path)
            
            # Salva nel database
            nuovo_file = FileEsercizio(
                nome_file=original_filename,  # Nome originale per visualizzazione
                nome_file_disco=unique_filename,  # Nome univoco su disco
                tipo_esercizio=tipo_esercizio,
                data_caricamento=datetime.now(),  # Cambiato da utcnow a now
                paziente_id=paziente_id,
                grafico_path=f"graphs/{graph_filename}" if success else None
            )
            db.session.add(nuovo_file)
            db.session.commit()
        return redirect(url_for('patient_detail', paziente_id=paziente_id))

    return render_template('patient_detail.html', paziente=paziente, files=files)

# ------------------- APRI FILE LOCALI -------------------

@app.route('/download_file/<int:file_id>')
def download_file(file_id):
    """Scarica il file originale"""
    file_record = FileEsercizio.query.get_or_404(file_id)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file_record.nome_file_disco)
    
    if os.path.exists(file_path):
        return send_file(
            file_path,
            as_attachment=True,
            download_name=file_record.nome_file  # Nome originale per il download
        )
    else:
        return redirect(request.referrer or url_for('index'))

@app.route('/visualizza/<int:file_id>')
def visualizza_file(file_id):
    file = FileEsercizio.query.get_or_404(file_id)
    return render_template('visualizza_esercizio.html', esercizio=file)

# Cancella paziente
@app.route('/delete_patient/<int:paziente_id>', methods=['POST'])
def delete_patient(paziente_id):
    paziente = Paziente.query.get_or_404(paziente_id)
    
    # prima cancella tutti i file associati
    files = FileEsercizio.query.filter_by(paziente_id=paziente_id).all()
    for f in files:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f.nome_file_disco)  # Usa nome_file_disco
        if os.path.exists(file_path):
            os.remove(file_path)
        # Rimuovi il grafico se esiste
        if f.grafico_path:
            graph_path = os.path.join('static', f.grafico_path)
            if os.path.exists(graph_path):
                os.remove(graph_path)
        db.session.delete(f)
    
    db.session.delete(paziente)
    db.session.commit()
    return redirect(url_for('index'))

# Cancella file esercizio
@app.route('/delete_file/<int:file_id>', methods=['POST'])
def delete_file(file_id):
    f = FileEsercizio.query.get_or_404(file_id)
    
    # Rimuovi il file dati usando il nome su disco
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], f.nome_file_disco)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Rimuovi il grafico se esiste
    if f.grafico_path:
        graph_path = os.path.join('static', f.grafico_path)
        if os.path.exists(graph_path):
            os.remove(graph_path)
    
    db.session.delete(f)
    db.session.commit()
    return redirect(request.referrer or url_for('index'))


# ------------------- FUNZIONE PER APRIRE IL BROWSER -------------------

def open_browser():
    """Apri il browser dopo un piccolo ritardo per assicurarsi che il server sia pronto"""
    time.sleep(1)
    webbrowser.open("http://127.0.0.1:5000")

# ------------------- AVVIO APP -------------------

if __name__ == '__main__':
    with app.app_context():
        if not os.path.exists('database.db'):
            db.create_all()
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
        if not os.path.exists('static/graphs'):
            os.makedirs('static/graphs')

    # Apri il browser solo nel processo principale del debugger
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        threading.Thread(target=open_browser).start()

    app.run(debug=True)
