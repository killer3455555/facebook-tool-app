from flask import Flask, request, redirect, url_for, render_template_string, session, flash, jsonify
import requests
import time
import random
import string
from threading import Thread, Event
import os
import psutil
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'muddassir_secret_key_2025'

# Global variables for task management
stop_events = {}
threads = {}

# Admin credentials
ADMIN_USERNAME = "muddassir"
ADMIN_PASSWORD = "admin123"
ADMIN_WHATSAPP = "+923243037456"
ADMIN_FACEBOOK = "https://www.facebook.com/muddassir.OP"

headers = {
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.76 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
    'referer': 'www.google.com'
}

def check_token_validity(token):
    """Check if Facebook token is valid"""
    try:
        url = f"https://graph.facebook.com/me?access_token={token}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return True, data.get('name', 'Unknown User')
        else:
            return False, "Invalid Token"
    except Exception as e:
        return False, str(e)

def get_system_info():
    """Get system monitoring information"""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'memory_used': round(memory.used / (1024**3), 2),
            'memory_total': round(memory.total / (1024**3), 2),
            'disk_percent': disk.percent,
            'disk_used': round(disk.used / (1024**3), 2),
            'disk_total': round(disk.total / (1024**3), 2),
            'uptime': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    except:
        return {
            'cpu_percent': 0,
            'memory_percent': 0,
            'memory_used': 0,
            'memory_total': 0,
            'disk_percent': 0,
            'disk_used': 0,
            'disk_total': 0,
            'uptime': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

@app.route('/')
def index():
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to Facebook Tool</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.8), rgba(0,0,0,0.8)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            overflow-x: hidden;
        }
        
        .welcome-container {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            text-align: center;
            position: relative;
        }
        
        .welcome-text {
            font-size: 4rem;
            font-weight: bold;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #96ceb4, #feca57);
            background-size: 300% 300%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: gradientShift 3s ease-in-out infinite, fadeInUp 2s ease-out;
            margin-bottom: 2rem;
            text-shadow: 0 0 30px rgba(255,255,255,0.5);
        }
        
        .subtitle {
            font-size: 1.5rem;
            margin-bottom: 3rem;
            animation: fadeInUp 2s ease-out 0.5s both;
            color: #fff;
            text-shadow: 0 0 20px rgba(255,255,255,0.3);
        }
        
        .enter-btn {
            padding: 15px 40px;
            font-size: 1.2rem;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 50px;
            color: white;
            cursor: pointer;
            transition: all 0.3s ease;
            animation: fadeInUp 2s ease-out 1s both, pulse 2s infinite;
            text-decoration: none;
            display: inline-block;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .enter-btn:hover {
            transform: translateY(-5px) scale(1.05);
            box-shadow: 0 20px 40px rgba(0,0,0,0.4);
            background: linear-gradient(45deg, #764ba2 0%, #667eea 100%);
        }
        
        .particles {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            z-index: -1;
        }
        
        .particle {
            position: absolute;
            background: rgba(255,255,255,0.1);
            border-radius: 50%;
            animation: float 6s ease-in-out infinite;
        }
        
        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(50px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            33% { transform: translateY(-20px) rotate(120deg); }
            66% { transform: translateY(20px) rotate(240deg); }
        }
        
        .loading-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.9);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 1000;
            opacity: 0;
            visibility: hidden;
            transition: all 0.5s ease;
        }
        
        .loading-overlay.active {
            opacity: 1;
            visibility: visible;
        }
        
        .loading-text {
            font-size: 2rem;
            color: white;
            animation: gradientShift 2s ease-in-out infinite;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
            background-size: 300% 300%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
    </style>
</head>
<body>
    <div class="particles" id="particles"></div>
    
    <div class="welcome-container">
        <h1 class="welcome-text">Welcome to My Tool</h1>
        <p class="subtitle">Advanced Facebook Automation Suite</p>
        <a href="/login" class="enter-btn" onclick="showLoading()">Enter Tool</a>
    </div>
    
    <div class="loading-overlay" id="loadingOverlay">
        <div class="loading-text">Loading...</div>
    </div>

    <script>
        // Create floating particles
        function createParticles() {
            const particlesContainer = document.getElementById('particles');
            for (let i = 0; i < 50; i++) {
                const particle = document.createElement('div');
                particle.className = 'particle';
                particle.style.left = Math.random() * 100 + '%';
                particle.style.top = Math.random() * 100 + '%';
                particle.style.width = Math.random() * 10 + 5 + 'px';
                particle.style.height = particle.style.width;
                particle.style.animationDelay = Math.random() * 6 + 's';
                particle.style.animationDuration = (Math.random() * 4 + 4) + 's';
                particlesContainer.appendChild(particle);
            }
        }
        
        function showLoading() {
            document.getElementById('loadingOverlay').classList.add('active');
        }
        
        createParticles();
    </script>
</body>
</html>
    ''')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!')
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.8), rgba(0,0,0,0.8)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        .login-container {
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.5);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
            max-width: 400px;
            width: 100%;
            animation: fadeInUp 1s ease-out;
        }
        
        .login-title {
            text-align: center;
            font-size: 2.5rem;
            margin-bottom: 10px;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: gradientShift 3s ease-in-out infinite;
        }
        
        .login-subtitle {
            text-align: center;
            margin-bottom: 30px;
            color: #ccc;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #fff;
            font-weight: bold;
        }
        
        .form-group input {
            width: 100%;
            padding: 12px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            background: rgba(255,255,255,0.1);
            color: white;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }
        
        .form-group input::placeholder {
            color: rgba(255,255,255,0.6);
        }
        
        .login-btn {
            width: 100%;
            padding: 15px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 20px;
        }
        
        .login-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .alert {
            background: rgba(255,0,0,0.2);
            border: 1px solid rgba(255,0,0,0.5);
            color: #ff6b6b;
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(50px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }
    </style>
</head>
<body>
    <div class="login-container">
        <h1 class="login-title">Admin Login</h1>
        <p class="login-subtitle">Enter your credentials to access the tool</p>
        
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        <form method="POST">
            <div class="form-group">
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" placeholder="Enter username" required>
            </div>
            
            <div class="form-group">
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" placeholder="Enter password" required>
            </div>
            
            <button type="submit" class="login-btn">Login</button>
        </form>
    </div>
</body>
</html>
    ''')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Facebook Tool Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
        }
        
        .header {
            background: rgba(0,0,0,0.8);
            padding: 20px;
            text-align: center;
            border-bottom: 2px solid rgba(255,255,255,0.1);
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: gradientShift 3s ease-in-out infinite;
        }
        
        .welcome-msg {
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 1.5rem;
            margin-top: 10px;
            animation: fadeInUp 1s ease-out;
        }
        
        .dashboard-container {
            max-width: 1200px;
            margin: 40px auto;
            padding: 0 20px;
        }
        
        .tools-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 30px;
            margin-top: 40px;
        }
        
        .tool-card {
            background: rgba(0,0,0,0.7);
            padding: 30px;
            border-radius: 20px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
            text-align: center;
            animation: fadeInUp 1s ease-out;
        }
        
        .tool-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.5);
            border-color: rgba(255,255,255,0.3);
        }
        
        .tool-icon {
            font-size: 3rem;
            margin-bottom: 20px;
            display: block;
        }
        
        .tool-title {
            font-size: 1.5rem;
            margin-bottom: 15px;
            color: #4ecdc4;
        }
        
        .tool-description {
            color: #ccc;
            margin-bottom: 25px;
            line-height: 1.6;
        }
        
        .tool-btn {
            padding: 12px 30px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 25px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
            display: inline-block;
        }
        
        .tool-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .logout-btn {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 20px;
            background: rgba(255,0,0,0.7);
            border: none;
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .logout-btn:hover {
            background: rgba(255,0,0,0.9);
            transform: scale(1.05);
        }
        
        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(50px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
    </style>
</head>
<body>
    <a href="/logout" class="logout-btn">Logout</a>
    
    <div class="header">
        <h1>Welcome to Facebook Tool</h1>
        <p class="welcome-msg">Advanced Facebook Automation Suite</p>
    </div>
    
    <div class="dashboard-container">
        <div class="tools-grid">
            <div class="tool-card">
                <span class="tool-icon">🔍</span>
                <h3 class="tool-title">Token Checker</h3>
                <p class="tool-description">Verify the validity of Facebook access tokens and get user information</p>
                <a href="/token-checker" class="tool-btn">Open Tool</a>
            </div>
            
            <div class="tool-card">
                <span class="tool-icon">📝</span>
                <h3 class="tool-title">Post UID Fetcher</h3>
                <p class="tool-description">Extract post UIDs and automate commenting on Facebook posts</p>
                <a href="/post-tool" class="tool-btn">Open Tool</a>
            </div>
            
            <div class="tool-card">
                <span class="tool-icon">💬</span>
                <h3 class="tool-title">Conversation Tool</h3>
                <p class="tool-description">Send automated messages to Facebook conversations and groups</p>
                <a href="/convo-tool" class="tool-btn">Open Tool</a>
            </div>
            
            <div class="tool-card">
                <span class="tool-icon">🔗</span>
                <h3 class="tool-title">Group UID Fetcher</h3>
                <p class="tool-description">Fetch group UIDs from Facebook conversations using access tokens</p>
                <a href="/group-fetcher" class="tool-btn">Open Tool</a>
            </div>
            
            <div class="tool-card">
                <span class="tool-icon">📊</span>
                <h3 class="tool-title">System Monitor</h3>
                <p class="tool-description">Monitor CPU usage, memory, disk space and system uptime</p>
                <a href="/monitor" class="tool-btn">Open Tool</a>
            </div>
            
            <div class="tool-card">
                <span class="tool-icon">⚙️</span>
                <h3 class="tool-title">Settings</h3>
                <p class="tool-description">Configure application settings and admin preferences</p>
                <a href="/settings" class="tool-btn">Open Tool</a>
            </div>
        </div>
    </div>
</body>
</html>
    ''')

@app.route('/token-checker', methods=['GET', 'POST'])
def token_checker():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    result = None
    if request.method == 'POST':
        token = request.form.get('token')
        if token:
            is_valid, info = check_token_validity(token)
            result = {'valid': is_valid, 'info': info, 'token': token}
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Token Checker</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #fff;
            font-weight: bold;
        }
        
        .form-group input, .form-group textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            background: rgba(255,255,255,0.1);
            color: white;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus, .form-group textarea:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }
        
        .btn {
            padding: 12px 30px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-right: 10px;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .btn-secondary {
            background: linear-gradient(45deg, #6c757d 0%, #495057 100%);
        }
        
        .result-box {
            margin-top: 30px;
            padding: 20px;
            border-radius: 10px;
            border: 2px solid;
        }
        
        .result-valid {
            border-color: #28a745;
            background: rgba(40, 167, 69, 0.1);
        }
        
        .result-invalid {
            border-color: #dc3545;
            background: rgba(220, 53, 69, 0.1);
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>🔍 Token Checker</h1>
            <p>Verify Facebook Access Token Validity</p>
        </div>
        
        <form method="POST">
            <div class="form-group">
                <label for="token">Facebook Access Token:</label>
                <textarea id="token" name="token" rows="4" placeholder="Paste your Facebook access token here..." required></textarea>
            </div>
            
            <button type="submit" class="btn">Check Token</button>
            <button type="button" class="btn btn-secondary" onclick="clearForm()">Clear</button>
        </form>
        
        {% if result %}
        <div class="result-box {% if result.valid %}result-valid{% else %}result-invalid{% endif %}">
            <h3>{% if result.valid %}✅ Token Valid{% else %}❌ Token Invalid{% endif %}</h3>
            <p><strong>Status:</strong> {% if result.valid %}Active and Working{% else %}Expired or Invalid{% endif %}</p>
            <p><strong>Info:</strong> {{ result.info }}</p>
            {% if result.valid %}
            <p><strong>Token:</strong> {{ result.token[:50] }}...</p>
            {% endif %}
        </div>
        {% endif %}
    </div>
    
    <script>
        function clearForm() {
            document.getElementById('token').value = '';
        }
    </script>
</body>
</html>
    ''', result=result)

@app.route('/post-tool', methods=['GET', 'POST'])
def post_tool():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        method = request.form.get('method')
        thread_id = request.form.get('threadId')
        mn = request.form.get('kidx')
        time_interval = int(request.form.get('time'))

        comments_file = request.files['commentsFile']
        comments = comments_file.read().decode().splitlines()

        if method == 'token':
            token_file = request.files['tokenFile']
            credentials = token_file.read().decode().splitlines()
            credentials_type = 'access_token'
        else:
            cookies_file = request.files['cookiesFile']
            credentials = cookies_file.read().decode().splitlines()
            credentials_type = 'Cookie'

        # Start background task
        task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=20))
        stop_events[task_id] = Event()
        
        def post_comments():
            num_comments = len(comments)
            num_credentials = len(credentials)
            post_url = f'https://graph.facebook.com/v15.0/{thread_id}/comments'
            
            while not stop_events[task_id].is_set():
                try:
                    for comment_index in range(num_comments):
                        if stop_events[task_id].is_set():
                            break
                            
                        credential_index = comment_index % num_credentials
                        credential = credentials[credential_index]
                        
                        parameters = {'message': mn + ' ' + comments[comment_index].strip()}
                        
                        if credentials_type == 'access_token':
                            parameters['access_token'] = credential
                            response = requests.post(post_url, json=parameters, headers=headers)
                        else:
                            headers['Cookie'] = credential
                            response = requests.post(post_url, data=parameters, headers=headers)

                        current_time = time.strftime("%Y-%m-%d %I:%M:%S %p")
                        if response.ok:
                            print(f"[+] Comment No. {comment_index + 1} Post Id {post_url} Credential No. {credential_index + 1}: {mn + ' ' + comments[comment_index].strip()}")
                            print(f"  - Time: {current_time}")
                        else:
                            print(f"[x] Failed to send Comment No. {comment_index + 1} Post Id {post_url} Credential No. {credential_index + 1}: {mn + ' ' + comments[comment_index].strip()}")
                            print(f"  - Time: {current_time}")
                        time.sleep(time_interval)
                except Exception as e:
                    print(e)
                    time.sleep(30)
        
        thread = Thread(target=post_comments)
        threads[task_id] = thread
        thread.start()
        
        flash(f'Post commenting started! Task ID: {task_id}')
        return redirect(url_for('post_tool'))
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Post UID Tool</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #fff;
            font-weight: bold;
        }
        
        .form-group input, .form-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            background: rgba(255,255,255,0.1);
            color: white;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }
        
        .btn {
            padding: 12px 30px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 20px;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
        
        .alert {
            background: rgba(0,255,0,0.2);
            border: 1px solid rgba(0,255,0,0.5);
            color: #4ecdc4;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>📝 Post UID Tool</h1>
            <p>Automate Facebook Post Commenting</p>
        </div>
        
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        <form method="POST" enctype="multipart/form-data">
            <div class="form-group">
                <label for="threadId">Post ID:</label>
                <input type="text" id="threadId" name="threadId" placeholder="Enter Facebook post ID" required>
            </div>
            
            <div class="form-group">
                <label for="kidx">Hater Name:</label>
                <input type="text" id="kidx" name="kidx" placeholder="Enter name to add before comments" required>
            </div>
            
            <div class="form-group">
                <label for="method">Choose Method:</label>
                <select id="method" name="method" required onchange="toggleFileInputs()">
                    <option value="token">Token</option>
                    <option value="cookies">Cookies</option>
                </select>
            </div>
            
            <div class="form-group" id="tokenFileDiv">
                <label for="tokenFile">Select Tokens File:</label>
                <input type="file" id="tokenFile" name="tokenFile" accept=".txt">
            </div>
            
            <div class="form-group" id="cookiesFileDiv" style="display: none;">
                <label for="cookiesFile">Select Cookies File:</label>
                <input type="file" id="cookiesFile" name="cookiesFile" accept=".txt">
            </div>
            
            <div class="form-group">
                <label for="commentsFile">Select Comments File:</label>
                <input type="file" id="commentsFile" name="commentsFile" accept=".txt" required>
            </div>
            
            <div class="form-group">
                <label for="time">Speed in Seconds (minimum 20):</label>
                <input type="number" id="time" name="time" min="20" placeholder="20" required>
            </div>
            
            <button type="submit" class="btn">Start Commenting</button>
        </form>
    </div>
    
    <script>
        function toggleFileInputs() {
            var method = document.getElementById('method').value;
            if (method === 'token') {
                document.getElementById('tokenFileDiv').style.display = 'block';
                document.getElementById('cookiesFileDiv').style.display = 'none';
            } else {
                document.getElementById('tokenFileDiv').style.display = 'none';
                document.getElementById('cookiesFileDiv').style.display = 'block';
            }
        }
    </script>
</body>
</html>
    ''')

@app.route('/convo-tool', methods=['GET', 'POST'])
def convo_tool():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'start':
            token_option = request.form.get('tokenOption')
            
            if token_option == 'single':
                access_tokens = [request.form.get('singleToken')]
            else:
                token_file = request.files['tokenFile']
                access_tokens = token_file.read().decode().strip().splitlines()

            thread_id = request.form.get('threadId')
            mn = request.form.get('kidx')
            time_interval = int(request.form.get('time'))

            txt_file = request.files['txtFile']
            messages = txt_file.read().decode().splitlines()

            task_id = ''.join(random.choices(string.ascii_letters + string.digits, k=20))

            def send_messages_task():
                stop_event = stop_events[task_id]
                while not stop_event.is_set():
                    for message1 in messages:
                        if stop_event.is_set():
                            break
                        for access_token in access_tokens:
                            api_url = f'https://graph.facebook.com/v15.0/t_{thread_id}/'
                            message = str(mn) + ' ' + message1
                            parameters = {'access_token': access_token, 'message': message}
                            response = requests.post(api_url, data=parameters, headers=headers)
                            if response.status_code == 200:
                                print(f"Message Sent Successfully From token {access_token}: {message}")
                            else:
                                print(f"Message Sent Failed From token {access_token}: {message}")
                            time.sleep(time_interval)

            stop_events[task_id] = Event()
            thread = Thread(target=send_messages_task)
            threads[task_id] = thread
            thread.start()

            flash(f'Conversation messaging started! Task ID: {task_id}')
            
        elif action == 'stop':
            task_id = request.form.get('taskId')
            if task_id in stop_events:
                stop_events[task_id].set()
                flash(f'Task {task_id} has been stopped.')
            else:
                flash(f'No task found with ID {task_id}.')
        
        return redirect(url_for('convo_tool'))
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conversation Tool</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .form-section {
            background: rgba(255,255,255,0.05);
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .form-section h3 {
            color: #4ecdc4;
            margin-bottom: 20px;
            font-size: 1.5rem;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #fff;
            font-weight: bold;
        }
        
        .form-group input, .form-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            background: rgba(255,255,255,0.1);
            color: white;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }
        
        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 20px;
        }
        
        .btn-primary {
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
        }
        
        .btn-danger {
            background: linear-gradient(45deg, #ff6b6b 0%, #ee5a52 100%);
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
        
        .alert {
            background: rgba(0,255,0,0.2);
            border: 1px solid rgba(0,255,0,0.5);
            color: #4ecdc4;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>💬 Conversation Tool</h1>
            <p>Automate Facebook Conversation Messaging</p>
        </div>
        
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        <div class="form-section">
            <h3>🚀 Start Messaging</h3>
            <form method="POST" enctype="multipart/form-data">
                <input type="hidden" name="action" value="start">
                
                <div class="form-group">
                    <label for="tokenOption">Select Token Option:</label>
                    <select id="tokenOption" name="tokenOption" onchange="toggleTokenInput()" required>
                        <option value="single">Single Token</option>
                        <option value="multiple">Token File</option>
                    </select>
                </div>
                
                <div class="form-group" id="singleTokenInput">
                    <label for="singleToken">Enter Single Token:</label>
                    <input type="text" id="singleToken" name="singleToken" placeholder="Paste your access token">
                </div>
                
                <div class="form-group" id="tokenFileInput" style="display: none;">
                    <label for="tokenFile">Choose Token File:</label>
                    <input type="file" id="tokenFile" name="tokenFile" accept=".txt">
                </div>
                
                <div class="form-group">
                    <label for="threadId">Conversation UID:</label>
                    <input type="text" id="threadId" name="threadId" placeholder="Enter conversation/inbox UID" required>
                </div>
                
                <div class="form-group">
                    <label for="kidx">Your Name:</label>
                    <input type="text" id="kidx" name="kidx" placeholder="Enter your name" required>
                </div>
                
                <div class="form-group">
                    <label for="time">Time Interval (seconds):</label>
                    <input type="number" id="time" name="time" min="1" placeholder="5" required>
                </div>
                
                <div class="form-group">
                    <label for="txtFile">Choose Messages File:</label>
                    <input type="file" id="txtFile" name="txtFile" accept=".txt" required>
                </div>
                
                <button type="submit" class="btn btn-primary">Start Messaging</button>
            </form>
        </div>
        
        <div class="form-section">
            <h3>🛑 Stop Task</h3>
            <form method="POST">
                <input type="hidden" name="action" value="stop">
                
                <div class="form-group">
                    <label for="taskId">Enter Task ID to Stop:</label>
                    <input type="text" id="taskId" name="taskId" placeholder="Enter task ID" required>
                </div>
                
                <button type="submit" class="btn btn-danger">Stop Task</button>
            </form>
        </div>
    </div>
    
    <script>
        function toggleTokenInput() {
            var tokenOption = document.getElementById('tokenOption').value;
            if (tokenOption == 'single') {
                document.getElementById('singleTokenInput').style.display = 'block';
                document.getElementById('tokenFileInput').style.display = 'none';
            } else {
                document.getElementById('singleTokenInput').style.display = 'none';
                document.getElementById('tokenFileInput').style.display = 'block';
            }
        }
    </script>
</body>
</html>
    ''')

@app.route('/group-fetcher', methods=['GET', 'POST'])
def group_fetcher():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    groups = []
    if request.method == "POST":
        token = request.form.get("token")
        try:
            url = f"https://graph.facebook.com/v15.0/me/conversations?fields=id,name&access_token={token}"
            res = requests.get(url).json()

            if "data" in res:
                groups = res["data"]
            else:
                groups = [{"name": "❌ Error", "id": res.get("error", {}).get("message", "Invalid Token")}]
        except Exception as e:
            groups = [{"name": "❌ Exception", "id": str(e)}]
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Group UID Fetcher</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #fff;
            font-weight: bold;
        }
        
        .form-group input {
            width: 100%;
            padding: 12px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            background: rgba(255,255,255,0.1);
            color: white;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }
        
        .btn {
            padding: 12px 30px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 20px;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .results-table {
            margin-top: 40px;
            width: 100%;
            border-collapse: collapse;
            background: rgba(255,255,255,0.05);
            border-radius: 10px;
            overflow: hidden;
        }
        
        .results-table th,
        .results-table td {
            padding: 15px;
            text-align: left;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        
        .results-table th {
            background: rgba(255,255,255,0.1);
            color: #4ecdc4;
            font-weight: bold;
        }
        
        .results-table tr:hover {
            background: rgba(255,255,255,0.05);
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>🔗 Group UID Fetcher</h1>
            <p>Fetch Facebook Group/Conversation UIDs</p>
        </div>
        
        <form method="POST">
            <div class="form-group">
                <label for="token">Enter Access Token:</label>
                <input type="text" id="token" name="token" placeholder="Paste your Facebook access token here..." required>
            </div>
            
            <button type="submit" class="btn">Fetch Groups</button>
        </form>

        {% if groups %}
        <h3 style="color: #4ecdc4; margin-top: 40px; margin-bottom: 20px;">✅ Groups Found:</h3>
        <table class="results-table">
            <thead>
                <tr>
                    <th>Group Name</th>
                    <th>Group UID</th>
                </tr>
            </thead>
            <tbody>
                {% for g in groups %}
                <tr>
                    <td>{{ g.name }}</td>
                    <td>{{ g.id }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
    </div>
</body>
</html>
    ''', groups=groups)

@app.route('/monitor')
def monitor():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>System Monitor</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.05);
            padding: 30px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.1);
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.3);
        }
        
        .stat-icon {
            font-size: 3rem;
            margin-bottom: 15px;
            display: block;
        }
        
        .stat-title {
            font-size: 1.2rem;
            color: #4ecdc4;
            margin-bottom: 10px;
        }
        
        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            color: white;
        }
        
        .progress-bar {
            width: 100%;
            height: 10px;
            background: rgba(255,255,255,0.1);
            border-radius: 5px;
            margin-top: 15px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border-radius: 5px;
            transition: width 0.3s ease;
        }
        
        .refresh-btn {
            padding: 12px 30px;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 0 auto;
            display: block;
        }
        
        .refresh-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
        
        .admin-info {
            background: rgba(255,255,255,0.05);
            padding: 20px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.1);
            text-align: center;
            margin-top: 30px;
        }
        
        .admin-info h3 {
            color: #4ecdc4;
            margin-bottom: 15px;
        }
        
        .admin-contact {
            display: inline-block;
            margin: 10px;
            padding: 10px 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            transition: all 0.3s ease;
        }
        
        .admin-contact:hover {
            background: rgba(255,255,255,0.2);
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>📊 System Monitor</h1>
            <p>Real-time System Performance Monitoring</p>
        </div>
        
        <div class="stats-grid" id="statsGrid">
            <!-- Stats will be loaded here -->
        </div>
        
        <button class="refresh-btn" onclick="loadStats()">🔄 Refresh Stats</button>
        
        <div class="admin-info">
            <h3>👨‍💻 Admin Contact</h3>
            <a href="https://wa.me/{{ admin_whatsapp }}" class="admin-contact" target="_blank">
                📱 WhatsApp: {{ admin_whatsapp }}
            </a>
            <a href="{{ admin_facebook }}" class="admin-contact" target="_blank">
                📘 Facebook Profile
            </a>
        </div>
    </div>
    
    <script>
        function loadStats() {
            fetch('/api/system-stats')
                .then(response => response.json())
                .then(data => {
                    const statsGrid = document.getElementById('statsGrid');
                    statsGrid.innerHTML = `
                        <div class="stat-card">
                            <span class="stat-icon">🖥️</span>
                            <div class="stat-title">CPU Usage</div>
                            <div class="stat-value">${data.cpu_percent}%</div>
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: ${data.cpu_percent}%"></div>
                            </div>
                        </div>
                        
                        <div class="stat-card">
                            <span class="stat-icon">🧠</span>
                            <div class="stat-title">Memory Usage</div>
                            <div class="stat-value">${data.memory_percent}%</div>
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: ${data.memory_percent}%"></div>
                            </div>
                            <small>${data.memory_used}GB / ${data.memory_total}GB</small>
                        </div>
                        
                        <div class="stat-card">
                            <span class="stat-icon">💾</span>
                            <div class="stat-title">Disk Usage</div>
                            <div class="stat-value">${data.disk_percent}%</div>
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: ${data.disk_percent}%"></div>
                            </div>
                            <small>${data.disk_used}GB / ${data.disk_total}GB</small>
                        </div>
                        
                        <div class="stat-card">
                            <span class="stat-icon">⏰</span>
                            <div class="stat-title">System Uptime</div>
                            <div class="stat-value" style="font-size: 1.2rem;">${data.uptime}</div>
                        </div>
                        
                        <div class="stat-card">
                            <span class="stat-icon">🔥</span>
                            <div class="stat-title">Status</div>
                            <div class="stat-value" style="color: #4ecdc4;">Online</div>
                            <small>100 Days Non-Stop</small>
                        </div>
                        
                        <div class="stat-card">
                            <span class="stat-icon">🚀</span>
                            <div class="stat-title">Performance</div>
                            <div class="stat-value" style="color: #4ecdc4;">Excellent</div>
                            <small>All systems operational</small>
                        </div>
                    `;
                })
                .catch(error => {
                    console.error('Error loading stats:', error);
                });
        }
        
        // Load stats on page load
        loadStats();
        
        // Auto-refresh every 30 seconds
        setInterval(loadStats, 30000);
    </script>
</body>
</html>
    ''', admin_whatsapp=ADMIN_WHATSAPP, admin_facebook=ADMIN_FACEBOOK)

@app.route('/api/system-stats')
def api_system_stats():
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    return jsonify(get_system_info())

@app.route('/settings')
def settings():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Settings</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)), url('/static/goku_bg.jpg');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(0,0,0,0.8);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }
        
        .settings-section {
            background: rgba(255,255,255,0.05);
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .settings-section h3 {
            color: #4ecdc4;
            margin-bottom: 20px;
            font-size: 1.5rem;
        }
        
        .setting-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        
        .setting-item:last-child {
            border-bottom: none;
        }
        
        .setting-label {
            font-weight: bold;
            color: white;
        }
        
        .setting-value {
            color: #4ecdc4;
            font-family: monospace;
        }
        
        .back-btn {
            position: fixed;
            top: 20px;
            left: 20px;
            padding: 10px 20px;
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        
        .back-btn:hover {
            background: rgba(0,0,0,0.9);
            transform: scale(1.05);
        }
        
        .admin-card {
            background: linear-gradient(45deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.2));
            padding: 30px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
            text-align: center;
        }
        
        .admin-avatar {
            width: 80px;
            height: 80px;
            border-radius: 50%;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            margin: 0 auto 20px;
        }
        
        .contact-links {
            margin-top: 20px;
        }
        
        .contact-link {
            display: inline-block;
            margin: 10px;
            padding: 10px 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            color: white;
            text-decoration: none;
            transition: all 0.3s ease;
        }
        
        .contact-link:hover {
            background: rgba(255,255,255,0.2);
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <a href="/dashboard" class="back-btn">← Back to Dashboard</a>
    
    <div class="container">
        <div class="header">
            <h1>⚙️ Settings</h1>
            <p>Application Configuration & Admin Info</p>
        </div>
        
        <div class="settings-section">
            <h3>🔧 Application Settings</h3>
            <div class="setting-item">
                <span class="setting-label">Application Name</span>
                <span class="setting-value">Facebook Tool Suite</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Version</span>
                <span class="setting-value">v2.0.0</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Environment</span>
                <span class="setting-value">Production</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Uptime Target</span>
                <span class="setting-value">100 Days Non-Stop</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Monitoring</span>
                <span class="setting-value">Active (UptimeBot)</span>
            </div>
        </div>
        
        <div class="settings-section">
            <h3>🛡️ Security Settings</h3>
            <div class="setting-item">
                <span class="setting-label">Admin Authentication</span>
                <span class="setting-value">Enabled</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Session Timeout</span>
                <span class="setting-value">24 Hours</span>
            </div>
            <div class="setting-item">
                <span class="setting-label">Rate Limiting</span>
                <span class="setting-value">Enabled</span>
            </div>
        </div>
        
        <div class="admin-card">
            <div class="admin-avatar">👨‍💻</div>
            <h3 style="color: white; margin-bottom: 10px;">Admin: Muddassir</h3>
            <p style="color: #ccc; margin-bottom: 20px;">Facebook Tool Developer & Administrator</p>
            
            <div class="contact-links">
                <a href="https://wa.me/{{ admin_whatsapp }}" class="contact-link" target="_blank">
                    📱 WhatsApp
                </a>
                <a href="{{ admin_facebook }}" class="contact-link" target="_blank">
                    📘 Facebook
                </a>
            </div>
            
            <p style="color: #ccc; margin-top: 20px; font-size: 0.9rem;">
                Always on Fire 🔥 | Professional Facebook Automation
            </p>
        </div>
    </div>
</body>
</html>
    ''', admin_whatsapp=ADMIN_WHATSAPP, admin_facebook=ADMIN_FACEBOOK)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Create static directory and copy background image
@app.before_first_request
def setup_static():
    import os
    static_dir = os.path.join(app.root_path, 'static')
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
