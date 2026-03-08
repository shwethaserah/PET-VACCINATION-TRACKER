
from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = 'pawtrack2026'

DATA_FILE = 'pets.json'
USERS_FILE = 'users.json'

def load_data(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, 'r') as f:
        return json.load(f)

def save_data(filepath, data):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def load_pets():
    return load_data(DATA_FILE)

def save_pets(pets):
    save_data(DATA_FILE, pets)

def get_pet(pet_id):
    for p in load_pets():
        if p['id'] == pet_id:
            return p
    return None

def get_alerts():
    alerts = []
    today = date.today()
    for pet in load_pets():
        for vac in pet.get('vaccinations', []):
            if vac.get('next_due'):
                try:
                    due = datetime.strptime(vac['next_due'], '%Y-%m-%d').date()
                    days_left = (due - today).days
                    if days_left <= 7:
                        alerts.append({
                            'pet': pet['name'],
                            'vaccine': vac['name'],
                            'due': vac['next_due'],
                            'days_left': days_left
                        })
                except:
                    pass
    return alerts

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_data(USERS_FILE)
        username = request.form['username']
        password = request.form['password']
        for u in users:
            if u['username'] == username and u['password'] == password:
                session['user'] = username
                return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        users = load_data(USERS_FILE)
        username = request.form['username']
        password = request.form['password']
        for u in users:
            if u['username'] == username:
                flash('Username already exists')
                return render_template('register.html')
        users.append({'username': username, 'password': password})
        save_data(USERS_FILE, users)
        session['user'] = username
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    pets = load_pets()
    alerts = get_alerts()
    return render_template('dashboard.html', pets=pets, alerts=alerts, user=session['user'])

@app.route('/pets', methods=['GET', 'POST'])
def pets():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('pets.html', pets=load_pets())

@app.route('/add_pet', methods=['GET', 'POST'])
def add_pet():
    if 'user' not in session:
        return redirect(url_for('login'))
    all_pets = load_pets()
    pet = {
        'id': len(all_pets) + 1,
        'name': request.form['name'],
        'type': request.form['type'],
        'breed': request.form['breed'],
        'age': request.form['age'],
        'weight': request.form['weight'],
        'owner': request.form['owner'],
        'notes': request.form['notes'],
        'vaccinations': []
    }
    all_pets.append(pet)
    save_pets(all_pets)
    return redirect(url_for('pets'))

@app.route('/delete_pet/<int:pet_id>', methods=['GET', 'POST'])
def delete_pet(pet_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    all_pets = [p for p in load_pets() if p['id'] != pet_id]
    save_pets(all_pets)
    return redirect(url_for('pets'))

@app.route('/vaccinations/<int:pet_id>', methods=['GET', 'POST'])
def vaccinations(pet_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    pet = get_pet(pet_id)
    return render_template('vaccinations.html', pet=pet)

@app.route('/add_vaccination/<int:pet_id>', methods=['GET', 'POST'])
def add_vaccination(pet_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    all_pets = load_pets()
    for pet in all_pets:
        if pet['id'] == pet_id:
            vac = {
                'name': request.form['name'],
                'date_given': request.form['date_given'],
                'next_due': request.form['next_due'],
                'vet': request.form['vet']
            }
            pet.setdefault('vaccinations', []).append(vac)
            break
    save_pets(all_pets)
    return redirect(url_for('vaccinations', pet_id=pet_id))

if __name__ == '__main__':
    app.run(debug=True)
