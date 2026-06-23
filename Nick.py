#!/usr/bin/env python3

from flask import Flask, render_template_string, request, jsonify
import random
import json
import os
import sys
import time
import hashlib

app = Flask(__name__)

BASE_DIR = "./BASE"
FILE1 = os.path.join(BASE_DIR, "1.txt")
FILE2 = os.path.join(BASE_DIR, "2.txt")
CONFIG_FILE = "config.json"
BLACKLIST_FILE = "blacklist.txt"

# ============ ЗАГРУЗКА ДАННЫХ ============

def load_config():
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {
            "separator": "",
            "case_mode": "title",
            "prefix": "",
            "suffix": "",
            "min_length": 5,
            "use_blacklist": True
        }

def load_lines(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []

def load_blacklist():
    if not os.path.exists(BLACKLIST_FILE):
        return set()
    with open(BLACKLIST_FILE, 'r', encoding='utf-8') as f:
        return set([line.strip().lower() for line in f if line.strip()])

def apply_case(word, mode):
    if mode == "lower":
        return word.lower()
    elif mode == "upper":
        return word.upper()
    elif mode == "title":
        return word.title()
    elif mode == "random":
        return ''.join(random.choice([c.upper(), c.lower()]) for c in word)
    elif mode == "leet":
        leet_map = {'a':'4','e':'3','i':'1','o':'0','s':'5','t':'7','z':'2'}
        return ''.join(leet_map.get(c.lower(), c) for c in word)
    return word

def generate_nick(words1, words2, config, blacklist):
    max_attempts = 100
    for _ in range(max_attempts):
        w1 = random.choice(words1)
        w2 = random.choice(words2)
        num = f"{random.randint(0, 999):03d}"

        sep = config.get("separator", "")
        raw = f"{w1}{sep}{w2}{num}"

        case_mode = config.get("case_mode", "title")
        prefix = config.get("prefix", "")
        suffix = config.get("suffix", "")
        raw = apply_case(raw, case_mode)
        nick = f"{prefix}{raw}{suffix}"

        min_len = config.get("min_length", 1)
        if len(nick) < min_len:
            continue

        if config.get("use_blacklist", True):
            if w1.lower() in blacklist or w2.lower() in blacklist:
                continue

        return nick
    return "[ERROR]"

# ============ HTML + CSS ============

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NICKFORGE | Xora Linux</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        @keyframes glitch {
            0% { text-shadow: 0 0 10px #ff0000, 0 0 20px #ff0000, 0 0 40px #ff0000; }
            50% { text-shadow: 0 0 20px #ff0000, 0 0 40px #ff0000, 0 0 80px #ff0000; }
            100% { text-shadow: 0 0 10px #ff0000, 0 0 20px #ff0000, 0 0 40px #ff0000; }
        }

        @keyframes scanline {
            0% { background-position: 0 0; }
            100% { background-position: 0 100%; }
        }

        body {
            background: #0a0000;
            color: #ff1a1a;
            font-family: 'Courier New', monospace;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
            overflow: hidden;
        }

        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: repeating-linear-gradient(
                0deg,
                rgba(255, 0, 0, 0.03) 0px,
                rgba(255, 0, 0, 0.03) 2px,
                transparent 2px,
                transparent 4px
            );
            pointer-events: none;
            z-index: 999;
        }

        body::after {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: radial-gradient(circle at center, transparent 50%, rgba(0,0,0,0.5) 100%);
            pointer-events: none;
            z-index: 998;
        }

        .container {
            background: rgba(26, 5, 5, 0.95);
            border: 2px solid #ff1a1a;
            border-radius: 12px;
            padding: 40px 50px;
            max-width: 900px;
            width: 100%;
            box-shadow: 0 0 60px rgba(255, 0, 0, 0.15), inset 0 0 60px rgba(255, 0, 0, 0.05);
            position: relative;
            z-index: 1;
            backdrop-filter: blur(10px);
        }

        .container::before {
            content: '';
            position: absolute;
            top: -2px;
            left: -2px;
            right: -2px;
            bottom: -2px;
            border-radius: 12px;
            background: linear-gradient(45deg, #ff1a1a, transparent, #ff1a1a);
            z-index: -1;
            opacity: 0.3;
        }

        .header {
            text-align: center;
            border-bottom: 2px solid #ff1a1a;
            padding-bottom: 15px;
            margin-bottom: 30px;
            position: relative;
        }

        .header h1 {
            font-size: 32px;
            letter-spacing: 6px;
            text-transform: uppercase;
            color: #ff1a1a;
            animation: glitch 2s infinite;
            font-weight: 900;
        }

        .header .subtitle {
            color: #990000;
            font-size: 12px;
            display: block;
            margin-top: 5px;
            letter-spacing: 3px;
            font-weight: 300;
        }

        .header .version {
            color: #661111;
            font-size: 10px;
            position: absolute;
            right: 0;
            top: 10px;
            letter-spacing: 1px;
        }

        .stats-bar {
            display: flex;
            justify-content: space-between;
            background: #0a0000;
            border: 1px solid #1a0505;
            padding: 8px 15px;
            border-radius: 6px;
            margin-bottom: 20px;
            font-size: 11px;
            color: #661111;
        }

        .stats-bar span {
            color: #ff1a1a;
            font-weight: bold;
        }

        .controls {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 12px;
            margin-bottom: 20px;
        }

        .control-group {
            display: flex;
            flex-direction: column;
        }

        .control-group.full {
            grid-column: span 3;
        }

        .control-group.half {
            grid-column: span 1;
        }

        .control-group label {
            font-size: 10px;
            color: #990000;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-bottom: 4px;
            font-weight: 600;
        }

        .control-group input,
        .control-group select {
            background: #0a0000;
            border: 1px solid #ff1a1a;
            color: #ff1a1a;
            padding: 8px 12px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            transition: all 0.3s;
        }

        .control-group input:focus,
        .control-group select:focus {
            outline: none;
            border-color: #ff4444;
            box-shadow: 0 0 20px rgba(255, 0, 0, 0.2);
        }

        .control-group input::placeholder {
            color: #441111;
        }

        .control-group select option {
            background: #0a0000;
            color: #ff1a1a;
        }

        .btn {
            background: #ff1a1a;
            color: #0a0000;
            border: none;
            padding: 16px 30px;
            font-size: 16px;
            font-weight: bold;
            font-family: 'Courier New', monospace;
            text-transform: uppercase;
            letter-spacing: 4px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.3s;
            width: 100%;
            margin-top: 5px;
            position: relative;
            overflow: hidden;
        }

        .btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            transition: left 0.5s;
        }

        .btn:hover::before {
            left: 100%;
        }

        .btn:hover {
            background: #ff4444;
            box-shadow: 0 0 40px rgba(255, 0, 0, 0.4);
            transform: scale(1.02);
        }

        .btn:active {
            transform: scale(0.97);
        }

        .btn .icon {
            margin-right: 10px;
        }

        .output-box {
            background: #0a0000;
            border: 1px solid #ff1a1a;
            border-radius: 4px;
            padding: 20px;
            margin-top: 20px;
            min-height: 120px;
            max-height: 400px;
            overflow-y: auto;
            font-size: 13px;
            line-height: 2;
            white-space: pre-wrap;
            word-break: break-all;
            font-family: 'Courier New', monospace;
            position: relative;
        }

        .output-box::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 40px;
            background: linear-gradient(to top, #0a0000, transparent);
            pointer-events: none;
            border-radius: 0 0 4px 4px;
        }

        .output-box::-webkit-scrollbar {
            width: 6px;
        }

        .output-box::-webkit-scrollbar-track {
            background: #0a0000;
        }

        .output-box::-webkit-scrollbar-thumb {
            background: #ff1a1a;
            border-radius: 3px;
        }

        .output-box::-webkit-scrollbar-thumb:hover {
            background: #ff4444;
        }

        .output-box .nick-line {
            padding: 2px 10px;
            border-left: 2px solid transparent;
            transition: all 0.2s;
        }

        .output-box .nick-line:hover {
            border-left-color: #ff1a1a;
            background: rgba(255, 0, 0, 0.05);
        }

        .footer {
            display: flex;
            justify-content: space-between;
            margin-top: 15px;
            font-size: 10px;
            color: #441111;
            border-top: 1px solid #1a0505;
            padding-top: 12px;
            letter-spacing: 1px;
        }

        .footer .xoraos {
            color: #ff1a1a;
            font-weight: bold;
        }

        .toast {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: #1a0505;
            border: 1px solid #ff1a1a;
            color: #ff1a1a;
            padding: 12px 20px;
            border-radius: 6px;
            font-size: 12px;
            font-family: 'Courier New', monospace;
            opacity: 0;
            transition: all 0.5s;
            z-index: 1000;
            pointer-events: none;
        }

        .toast.show {
            opacity: 1;
            transform: translateY(0);
        }

        .toast.hide {
            opacity: 0;
            transform: translateY(20px);
        }

        .preset-buttons {
            display: flex;
            gap: 8px;
            margin-top: 10px;
            flex-wrap: wrap;
        }

        .preset-btn {
            background: #1a0505;
            border: 1px solid #661111;
            color: #990000;
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 10px;
            font-family: 'Courier New', monospace;
            cursor: pointer;
            transition: all 0.3s;
            letter-spacing: 1px;
        }

        .preset-btn:hover {
            border-color: #ff1a1a;
            color: #ff1a1a;
            background: #0a0000;
        }

        @media (max-width: 700px) {
            .container {
                padding: 20px;
                margin: 10px;
                border-radius: 8px;
            }

            .controls {
                grid-template-columns: 1fr 1fr;
            }

            .control-group.full {
                grid-column: span 2;
            }

            .header h1 {
                font-size: 22px;
                letter-spacing: 3px;
            }

            .header .version {
                position: static;
                display: block;
                margin-top: 5px;
            }

            .preset-buttons {
                justify-content: center;
            }
        }

        @media (max-width: 450px) {
            .controls {
                grid-template-columns: 1fr;
            }

            .control-group.full {
                grid-column: span 1;
            }

            .stats-bar {
                flex-wrap: wrap;
                gap: 5px;
                font-size: 9px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ NICKFORGE</h1>
            <span class="subtitle">⟡ DARK TOOL v3.0 ⟡</span>
            <span class="version">Xora Linux</span>
        </div>

        <div class="stats-bar">
            <div>🔴 BASE: <span id="stats1">0</span> | <span id="stats2">0</span></div>
            <div>⚡ ENGINE: <span>ACTIVE</span></div>
            <div>🔐 BLACKLIST: <span id="blacklistStatus">ON</span></div>
        </div>

        <div class="controls">
            <div class="control-group">
                <label>COUNT</label>
                <input type="number" id="count" value="10" min="1" max="999">
            </div>

            <div class="control-group">
                <label>SEPARATOR</label>
                <input type="text" id="separator" placeholder="none" maxlength="3">
            </div>

            <div class="control-group">
                <label>CASE</label>
                <select id="case_mode">
                    <option value="title">TITLE</option>
                    <option value="lower">LOWER</option>
                    <option value="upper">UPPER</option>
                    <option value="random">RANDOM</option>
                    <option value="leet">LEET</option>
                </select>
            </div>

            <div class="control-group">
                <label>PREFIX</label>
                <input type="text" id="prefix" placeholder="X_">
            </div>

            <div class="control-group">
                <label>SUFFIX</label>
                <input type="text" id="suffix" placeholder="_2026">
            </div>

            <div class="control-group">
                <label>MIN LENGTH</label>
                <input type="number" id="min_length" value="5" min="1" max="50">
            </div>

            <div class="control-group full">
                <label>BLACKLIST</label>
                <select id="use_blacklist">
                    <option value="true">ENABLED</option>
                    <option value="false">DISABLED</option>
                </select>
            </div>

            <div class="control-group full">
                <label>PRESETS</label>
                <div class="preset-buttons">
                    <button class="preset-btn" data-sep="" data-case="title" data-prefix="" data-suffix="">DEFAULT</button>
                    <button class="preset-btn" data-sep="_" data-case="lower" data-prefix="" data-suffix="">UNDERSCORE</button>
                    <button class="preset-btn" data-sep="-" data-case="title" data-prefix="" data-suffix="">DASH</button>
                    <button class="preset-btn" data-sep="" data-case="upper" data-prefix="" data-suffix="_X">UPPER_X</button>
                    <button class="preset-btn" data-sep="" data-case="leet" data-prefix="" data-suffix="">LEET</button>
                    <button class="preset-btn" data-sep="" data-case="title" data-prefix="X_" data-suffix="">Xora Linux</button>
                </div>
            </div>
        </div>

        <button class="btn" id="generateBtn">
            <span class="icon">🔴</span> FORGE NICK
        </button>

        <div class="output-box" id="output">[ SYSTEM READY ]<br>➜ Нажми "FORGE NICK" для генерации</div>

        <div class="footer">
            <div>⚡ NICKFORGE v3.0</div>
            <div class="xoraos">⧩ Xora Linux | Made by @ZAASHILGLAZA</div>
            <div id="timestamp">00:00:00</div>
        </div>
    </div>

    <div class="toast" id="toast">✅ Готово</div>

    <script>
        // ===== TIMESTAMP =====
        function updateTimestamp() {
            const now = new Date();
            document.getElementById('timestamp').textContent = now.toTimeString().slice(0,8);
        }
        setInterval(updateTimestamp, 1000);
        updateTimestamp();

        // ===== PRESETS =====
        document.querySelectorAll('.preset-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                document.getElementById('separator').value = this.dataset.sep;
                document.getElementById('case_mode').value = this.dataset.case;
                document.getElementById('prefix').value = this.dataset.prefix;
                document.getElementById('suffix').value = this.dataset.suffix;
                showToast('✅ Preset loaded: ' + this.textContent);
            });
        });

        // ===== TOAST =====
        function showToast(msg) {
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.className = 'toast show';
            clearTimeout(toast._timeout);
            toast._timeout = setTimeout(() => {
                toast.className = 'toast hide';
            }, 2000);
        }

        // ===== GENERATE =====
        document.getElementById('generateBtn').addEventListener('click', function() {
            const btn = this;
            btn.textContent = '⏳ FORGING...';
            btn.disabled = true;

            const count = document.getElementById('count').value || 10;
            const separator = document.getElementById('separator').value || '';
            const case_mode = document.getElementById('case_mode').value;
            const prefix = document.getElementById('prefix').value || '';
            const suffix = document.getElementById('suffix').value || '';
            const min_length = document.getElementById('min_length').value || 5;
            const use_blacklist = document.getElementById('use_blacklist').value === 'true';

            fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    count: parseInt(count),
                    separator: separator,
                    case_mode: case_mode,
                    prefix: prefix,
                    suffix: suffix,
                    min_length: parseInt(min_length),
                    use_blacklist: use_blacklist
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    document.getElementById('output').innerHTML = '❌ ' + data.error;
                    document.getElementById('output').style.borderColor = '#ff4444';
                    showToast('❌ Error');
                } else {
                    let html = data.nicks.map(n => `<div class="nick-line">➜ ${n}</div>`).join('');
                    document.getElementById('output').innerHTML = html;
                    document.getElementById('output').style.borderColor = '#ff1a1a';
                    showToast('✅ ' + data.nicks.length + ' nicks forged');
                }
            })
            .catch(err => {
                document.getElementById('output').innerHTML = '❌ ERROR: ' + err.message;
                document.getElementById('output').style.borderColor = '#ff4444';
                showToast('❌ Fatal error');
            })
            .finally(() => {
                btn.textContent = '🔴 FORGE NICK';
                btn.disabled = false;
            });
        });

        // ===== STATS =====
        fetch('/stats')
            .then(response => response.json())
            .then(data => {
                document.getElementById('stats1').textContent = data.words1 || 0;
                document.getElementById('stats2').textContent = data.words2 || 0;
                document.getElementById('blacklistStatus').textContent = data.blacklist ? 'ON' : 'OFF';
            });

        // ===== ENTER KEY =====
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && e.target.tagName !== 'BUTTON') {
                document.getElementById('generateBtn').click();
            }
        });
    </script>
</body>
</html>
'''

# ============ FLASK ============

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/stats')
def stats():
    words1 = load_lines(FILE1)
    words2 = load_lines(FILE2)
    blacklist = load_blacklist()
    return jsonify({
        'words1': len(words1),
        'words2': len(words2),
        'blacklist': len(blacklist) > 0
    })

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json

    config = {
        'separator': data.get('separator', ''),
        'case_mode': data.get('case_mode', 'title'),
        'prefix': data.get('prefix', ''),
        'suffix': data.get('suffix', ''),
        'min_length': data.get('min_length', 5),
        'use_blacklist': data.get('use_blacklist', True)
    }

    words1 = load_lines(FILE1)
    words2 = load_lines(FILE2)
    blacklist = load_blacklist() if config['use_blacklist'] else set()

    if not words1 or not words2:
        return jsonify({'error': 'BASE EMPTY. Check files.'})

    count = data.get('count', 10)
    if count > 1000:
        count = 1000

    nicks = []
    for _ in range(count):
        nick = generate_nick(words1, words2, config, blacklist)
        nicks.append(nick)

    return jsonify({'nicks': nicks})

if __name__ == '__main__':
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║   🔴  NICKFORGE v3.0  🔴                          ║
    ║   ⚡  Dark Tool by ZAASGILGLAZA  ⚡               ║
    ║   ─────────────────────────────────────           ║
    ║   ➜ http://localhost:5000                         ║
    ║   ➜ Blood Theme | Cyberpunk | Dark                ║
    ╚═══════════════════════════════════════════════════╝
    """)
    app.run(host='0.0.0.0', port=5000, debug=False)