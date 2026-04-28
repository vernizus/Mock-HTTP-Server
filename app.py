#!/usr/bin/env python3
import ipaddress
from flask import Flask, request, jsonify

app = Flask(__name__)

_PRIVATE_NETS = [
    ipaddress.ip_network('10.0.0.0/8'),
    ipaddress.ip_network('172.16.0.0/12'),
    ipaddress.ip_network('192.168.0.0/16'),
    ipaddress.ip_network('127.0.0.0/8'),
    ipaddress.ip_network('169.254.0.0/16'),
    ipaddress.ip_network('fc00::/7'),
    ipaddress.ip_network('::1/128'),
]


def _is_private(ip_str):
    try:
        ip = ipaddress.ip_address(ip_str)
        return any(ip in net for net in _PRIVATE_NETS)
    except ValueError:
        return True


def get_client_ip():
    """Replica el comportamiento de $http_x_forwarded_for de Nginx.
    Recorre X-Forwarded-For de izquierda a derecha y devuelve
    la primera IP pública (WAN). Si todas son privadas, devuelve
    la más a la izquierda etiquetada como LAN.
    Retorna: (ip_str, 'WAN'|'LAN')
    """
    xff = request.headers.get('X-Forwarded-For', '')
    if xff:
        ips = [x.strip() for x in xff.split(',') if x.strip()]
        for ip in ips:
            if not _is_private(ip):
                return ip, 'WAN'
        if ips:
            return ips[0], 'LAN'

    real_ip = request.headers.get('X-Real-IP', '')
    if real_ip:
        return real_ip, ('LAN' if _is_private(real_ip) else 'WAN')

    addr = request.remote_addr or '0.0.0.0'
    return addr, ('LAN' if _is_private(addr) else 'WAN')


def make_error_page(code, title, subtitle, causes, color, gradient, highlight):
    client_ip, ip_type = get_client_ip()
    badge_color = '#43a047' if ip_type == 'WAN' else '#f57c00'
    causes_li = ''.join(f'<li>{c}</li>' for c in causes)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{code} {title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, {gradient});
            min-height: 100vh;
            display: flex; align-items: center; justify-content: center;
            padding: 20px;
        }}
        .card {{
            background: white; border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            padding: 60px 40px; max-width: 600px; width: 100%; text-align: center;
        }}
        .code {{ font-size: 96px; font-weight: bold; color: {color}; line-height: 1; margin-bottom: 16px; }}
        h1 {{ color: #222; margin-bottom: 12px; font-size: 28px; }}
        .subtitle {{ color: #666; font-size: 15px; margin-bottom: 28px; line-height: 1.6; }}
        .details {{
            background: {highlight}; border-left: 4px solid {color};
            padding: 14px 16px; border-radius: 6px; margin: 20px 0;
            text-align: left; font-size: 14px; color: #555;
        }}
        .details ul {{ margin-top: 8px; margin-left: 18px; line-height: 1.9; }}
        .client-info {{
            background: #f8f8f8; padding: 10px 14px; border-radius: 6px;
            margin: 12px 0; font-size: 12px; color: #777;
        }}
        .back-btn {{
            display: inline-block; background: {color}; color: white;
            padding: 12px 32px; border-radius: 6px; font-size: 15px;
            text-decoration: none; margin-top: 16px; transition: all 0.25s ease;
        }}
        .back-btn:hover {{ opacity: 0.85; transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,0,0,0.2); }}
    </style>
</head>
<body>
    <div class="card">
        <div class="code">{code}</div>
        <h1>{title}</h1>
        <p class="subtitle">{subtitle}</p>
        <div class="details">
            <strong>Common causes:</strong>
            <ul>{causes_li}</ul>
        </div>
        <div class="client-info">
            Your IP: <strong>{client_ip}</strong>&nbsp;<span style="background:{badge_color};color:white;padding:2px 8px;border-radius:3px;font-size:10px;font-weight:700;">{ip_type}</span>
            &nbsp;|&nbsp;Host: <strong>{request.host}</strong>
        </div>
        <a href="/" class="back-btn">&#8592; Back to Home</a>
    </div>
</body>
</html>""", code


@app.route('/')
def home():
    client_ip, ip_type = get_client_ip()
    badge_color = '#43a047' if ip_type == 'WAN' else '#f57c00'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HTTP Status Code Tester</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex; align-items: flex-start; justify-content: center;
            padding: 40px 20px;
        }}
        .container {{
            background: white; border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            padding: 40px; max-width: 960px; width: 100%;
        }}
        h1 {{ color: #222; text-align: center; margin-bottom: 6px; font-size: 26px; }}
        .tagline {{ color: #888; text-align: center; font-size: 13px; margin-bottom: 24px; }}
        .server-info {{
            background: #e8f5e9; border-left: 4px solid #43a047;
            padding: 12px 16px; border-radius: 6px; margin-bottom: 32px;
            font-size: 13px; color: #444;
        }}
        .server-info strong {{ color: #2e7d32; }}
        .category {{ margin-bottom: 28px; }}
        .cat-title {{
            font-size: 12px; font-weight: 700; letter-spacing: 0.08em;
            text-transform: uppercase; padding: 5px 12px; border-radius: 4px;
            display: inline-block; margin-bottom: 12px; color: white;
        }}
        .btn-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
            gap: 10px;
        }}
        .btn {{
            padding: 14px 8px; border-radius: 8px; color: white;
            text-decoration: none; text-align: center;
            transition: all 0.2s ease;
            display: flex; flex-direction: column; align-items: center; gap: 3px;
        }}
        .btn:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,0.25); filter: brightness(1.1); }}
        .btn .bcode {{ font-size: 22px; font-weight: 700; line-height: 1; }}
        .btn .blabel {{ font-size: 10px; opacity: 0.88; line-height: 1.3; }}
        .divider {{ border: none; border-top: 1px solid #eee; margin: 24px 0; }}
        .api-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 12px; }}
        .api-row {{
            background: #f7f7f7; border: 1px solid #e0e0e0;
            border-radius: 8px; padding: 12px 16px;
            display: flex; align-items: center; gap: 12px;
        }}
        .method-tag {{
            background: #1e88e5; color: white; padding: 3px 9px;
            border-radius: 4px; font-size: 11px; font-weight: bold;
            font-family: monospace; flex-shrink: 0;
        }}
        .api-path {{ font-family: monospace; font-size: 14px; color: #333; }}
        .api-desc {{ font-size: 12px; color: #999; margin-left: auto; }}
        .sim-panel {{ background: #16213e; border-radius: 10px; padding: 20px; margin-top: 4px; }}
        .sim-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px; margin-bottom: 14px; }}
        .sim-btn {{
            border: none; cursor: pointer; border-radius: 8px; color: white;
            padding: 14px 10px; text-align: center; display: flex;
            flex-direction: column; align-items: center; gap: 4px;
            transition: all 0.2s ease; font-family: inherit;
        }}
        .sim-btn:hover {{ transform: translateY(-2px); filter: brightness(1.15); box-shadow: 0 6px 18px rgba(0,0,0,0.35); }}
        .sim-btn:disabled {{ opacity: 0.45; cursor: not-allowed; transform: none; filter: none; box-shadow: none; }}
        .sim-btn strong {{ font-size: 14px; }}
        .sim-btn .sim-sub {{ font-size: 10px; opacity: 0.82; line-height: 1.3; }}
        .sim-progress-wrap {{ background: #0f3460; border-radius: 3px; height: 5px; margin-bottom: 10px; }}
        .sim-progress {{ height: 5px; background: #e94560; border-radius: 3px; width: 0; transition: width 0.25s; }}
        .sim-log {{
            background: #0a1628; border-radius: 6px; padding: 12px 14px;
            font-family: 'Courier New', monospace; font-size: 12px; color: #7ec8e3;
            min-height: 72px; max-height: 150px; overflow-y: auto;
            white-space: pre; line-height: 1.6;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>HTTP Status Code Tester</h1>
        <p class="tagline">Local mock server &mdash; test any HTTP response with real IP capture</p>

        <div class="server-info">
            Status: <strong>200 OK &mdash; Running</strong> &nbsp;|&nbsp;
            Your IP: <strong>{client_ip}</strong>&nbsp;<span style="background:{badge_color};color:white;padding:2px 8px;border-radius:3px;font-size:10px;font-weight:700;">{ip_type}</span>
            &nbsp;|&nbsp; Host: <strong>{request.host}</strong>
        </div>

        <!-- 2xx -->
        <div class="category">
            <div class="cat-title" style="background:#43a047;">2xx &mdash; Success</div>
            <div class="btn-grid">
                <a href="/" class="btn" style="background:#43a047;">
                    <span class="bcode">200</span><span class="blabel">OK</span>
                </a>
                <a href="/201" class="btn" style="background:#2e7d32;">
                    <span class="bcode">201</span><span class="blabel">Created</span>
                </a>
                <a href="/204" class="btn" title="Returns empty response — test with curl" style="background:#1b5e20;">
                    <span class="bcode">204</span><span class="blabel">No Content</span>
                </a>
            </div>
        </div>

        <!-- 3xx -->
        <div class="category">
            <div class="cat-title" style="background:#00897b;">3xx &mdash; Redirection</div>
            <div class="btn-grid">
                <a href="/301" class="btn" style="background:#00897b;">
                    <span class="bcode">301</span><span class="blabel">Moved Permanently</span>
                </a>
                <a href="/302" class="btn" style="background:#00796b;">
                    <span class="bcode">302</span><span class="blabel">Found</span>
                </a>
                <a href="/307" class="btn" style="background:#006064;">
                    <span class="bcode">307</span><span class="blabel">Temp Redirect</span>
                </a>
                <a href="/308" class="btn" style="background:#004d40;">
                    <span class="bcode">308</span><span class="blabel">Perm Redirect</span>
                </a>
            </div>
        </div>

        <!-- 4xx -->
        <div class="category">
            <div class="cat-title" style="background:#e53935;">4xx &mdash; Client Errors</div>
            <div class="btn-grid">
                <a href="/400" class="btn" style="background:#e65100;">
                    <span class="bcode">400</span><span class="blabel">Bad Request</span>
                </a>
                <a href="/401" class="btn" style="background:#c62828;">
                    <span class="bcode">401</span><span class="blabel">Unauthorized</span>
                </a>
                <a href="/403" class="btn" style="background:#6a1b9a;">
                    <span class="bcode">403</span><span class="blabel">Forbidden</span>
                </a>
                <a href="/404" class="btn" style="background:#1565c0;">
                    <span class="bcode">404</span><span class="blabel">Not Found</span>
                </a>
                <a href="/405" class="btn" style="background:#bf360c;">
                    <span class="bcode">405</span><span class="blabel">Method Not Allowed</span>
                </a>
                <a href="/408" class="btn" style="background:#4e342e;">
                    <span class="bcode">408</span><span class="blabel">Request Timeout</span>
                </a>
                <a href="/409" class="btn" style="background:#37474f;">
                    <span class="bcode">409</span><span class="blabel">Conflict</span>
                </a>
                <a href="/410" class="btn" style="background:#455a64;">
                    <span class="bcode">410</span><span class="blabel">Gone</span>
                </a>
                <a href="/422" class="btn" style="background:#880e4f;">
                    <span class="bcode">422</span><span class="blabel">Unprocessable Entity</span>
                </a>
                <a href="/429" class="btn" style="background:#b71c1c;">
                    <span class="bcode">429</span><span class="blabel">Too Many Requests</span>
                </a>
                <a href="/451" class="btn" style="background:#212121;">
                    <span class="bcode">451</span><span class="blabel">Unavailable Legal</span>
                </a>
            </div>
        </div>

        <!-- 5xx -->
        <div class="category">
            <div class="cat-title" style="background:#b71c1c;">5xx &mdash; Server Errors</div>
            <div class="btn-grid">
                <a href="/500" class="btn" style="background:#c62828;">
                    <span class="bcode">500</span><span class="blabel">Internal Server Error</span>
                </a>
                <a href="/501" class="btn" style="background:#ad1457;">
                    <span class="bcode">501</span><span class="blabel">Not Implemented</span>
                </a>
                <a href="/502" class="btn" style="background:#b71c1c;">
                    <span class="bcode">502</span><span class="blabel">Bad Gateway</span>
                </a>
                <a href="/503" class="btn" style="background:#6a1b9a;">
                    <span class="bcode">503</span><span class="blabel">Service Unavailable</span>
                </a>
                <a href="/504" class="btn" style="background:#4a148c;">
                    <span class="bcode">504</span><span class="blabel">Gateway Timeout</span>
                </a>
            </div>
        </div>

        <hr class="divider">

        <!-- API -->
        <div class="cat-title" style="background:#546e7a;">API Endpoints</div>
        <div class="api-list">
            <div class="api-row">
                <span class="method-tag">GET</span>
                <span class="api-path">/ip</span>
                <span class="api-desc">Client IP info as JSON</span>
            </div>
            <div class="api-row">
                <span class="method-tag">GET</span>
                <span class="api-path">/health</span>
                <span class="api-desc">Health check</span>
            </div>
        </div>

        <hr class="divider">

        <div class="cat-title" style="background:#7f0000;">Attack Simulation
            <span style="font-weight:400;font-size:10px;opacity:0.75;margin-left:6px;">triggers Suricata rules 9000080 &amp; 9000081</span>
        </div>
        <div class="sim-panel">
            <div class="sim-grid">
                <button class="sim-btn" id="btnBrute401"
                    onclick="simBrute(401,10,'btnBrute401')" style="background:#c62828;">
                    <strong>Brute Force 401</strong>
                    <span class="sim-sub">10 &times; /401 &middot; SID&nbsp;9000080</span>
                </button>
                <button class="sim-btn" id="btnBrute403"
                    onclick="simBrute(403,10,'btnBrute403')" style="background:#6a1b9a;">
                    <strong>Brute Force 403</strong>
                    <span class="sim-sub">10 &times; /403 &middot; SID&nbsp;9000081</span>
                </button>
                <button class="sim-btn" id="btnFlood"
                    onclick="simFlood(50,'btnFlood')" style="background:#b71c1c;">
                    <strong>HTTP Flood</strong>
                    <span class="sim-sub">50 concurrent &middot; rate limit test</span>
                </button>
                <button class="sim-btn" id="btnSQLi"
                    onclick="simSQLi('btnSQLi')" style="background:#e65100;">
                    <strong>SQL Injection</strong>
                    <span class="sim-sub">5 payloads &middot; SID&nbsp;9000030</span>
                </button>
                <button class="sim-btn" id="btnXSS"
                    onclick="simXSS('btnXSS')" style="background:#00695c;">
                    <strong>XSS</strong>
                    <span class="sim-sub">4 payloads &middot; SID&nbsp;9000033</span>
                </button>
            </div>
            <div class="sim-progress-wrap"><div id="simProgress" class="sim-progress"></div></div>
            <div id="simLog" class="sim-log">Ready — click a button to start a simulation.</div>
        </div>
    </div>
    <script>
    async function simBrute(code, count, btnId) {{
        const log = document.getElementById('simLog');
        const prog = document.getElementById('simProgress');
        const btn = document.getElementById(btnId);
        btn.disabled = true;
        log.textContent = 'Brute force /' + code + ': sending ' + count + ' requests...\\n';
        prog.style.width = '0%';
        for (let i = 1; i <= count; i++) {{
            try {{
                const r = await fetch('/' + code);
                log.textContent += '[' + i + '/' + count + '] HTTP ' + r.status + '\\n';
            }} catch(e) {{
                log.textContent += '[' + i + '/' + count + '] network error\\n';
            }}
            prog.style.width = (i / count * 100) + '%';
            log.scrollTop = log.scrollHeight;
            await new Promise(res => setTimeout(res, 150));
        }}
        const sid = code == 401 ? '9000080' : '9000081';
        log.textContent += '\\nDone! Watch fast.log for SID ' + sid + ' alert.\\n';
        btn.disabled = false;
        setTimeout(() => {{ prog.style.width = '0%'; }}, 2500);
    }}

    async function simFlood(count, btnId) {{
        const log = document.getElementById('simLog');
        const prog = document.getElementById('simProgress');
        const btn = document.getElementById(btnId);
        const eps = ['/', '/401', '/403', '/404', '/500', '/429'];
        btn.disabled = true;
        log.textContent = 'HTTP flood: firing ' + count + ' concurrent requests...\\n';
        prog.style.width = '35%';
        const t0 = Date.now();
        const results = await Promise.allSettled(
            [...Array(count)].map((_, i) => fetch(eps[i % eps.length]).then(r => r.status))
        );
        const ms = Date.now() - t0;
        const tally = {{}};
        results.forEach(r => {{
            const k = r.status === 'fulfilled' ? String(r.value) : 'err';
            tally[k] = (tally[k] || 0) + 1;
        }});
        const summary = Object.keys(tally).sort().map(k => k + ':' + tally[k] + 'x').join('  ');
        log.textContent += count + ' requests in ' + ms + 'ms\\n' + summary + '\\n';
        log.textContent += '\\nCheck fast.log — 401/403 thresholds may have fired.\\n';
        prog.style.width = '100%';
        btn.disabled = false;
        setTimeout(() => {{ prog.style.width = '0%'; }}, 2500);
    }}

    async function simSQLi(btnId) {{
        const log = document.getElementById('simLog');
        const prog = document.getElementById('simProgress');
        const btn = document.getElementById(btnId);
        const payloads = [
            "/?id=1%27%20OR%20%271%27%3D%271",
            "/?q=1%20UNION%20SELECT%201%2C2%2C3",
            "/?search=admin%27--%20",
            "/?user=1%27%20AND%20sleep(5)--%20",
            "/?id=%27%20OR%201%3D1%20--%20"
        ];
        btn.disabled = true;
        log.textContent = 'SQL injection: firing ' + payloads.length + ' payloads...\\n';
        prog.style.width = '0%';
        for (let i = 0; i < payloads.length; i++) {{
            try {{
                const r = await fetch(payloads[i]);
                log.textContent += '[' + (i+1) + '] ' + decodeURIComponent(payloads[i]).slice(0,45) + '\\n      → HTTP ' + r.status + '\\n';
            }} catch(e) {{
                log.textContent += '[' + (i+1) + '] error\\n';
            }}
            prog.style.width = ((i+1) / payloads.length * 100) + '%';
            log.scrollTop = log.scrollHeight;
            await new Promise(res => setTimeout(res, 250));
        }}
        log.textContent += '\\nDone! Watch fast.log for SID 9000030.\\n';
        btn.disabled = false;
        setTimeout(() => {{ prog.style.width = '0%'; }}, 2500);
    }}

    async function simXSS(btnId) {{
        const log = document.getElementById('simLog');
        const prog = document.getElementById('simProgress');
        const btn = document.getElementById(btnId);
        const payloads = [
            "/?q=%3Cscript%3Ealert(1)%3C%2Fscript%3E",
            "/?search=%3Cscript%20src%3Dhttp%3A%2F%2Fevil.com%3E%3C%2Fscript%3E",
            "/?name=%3Cimg%20src%3Dx%20onerror%3Dalert(document.cookie)%3E",
            "/?comment=%3Cscript%3Edocument.location%3D%27http%3A%2F%2Fevil.com%2F%27%3C%2Fscript%3E"
        ];
        btn.disabled = true;
        log.textContent = 'XSS: firing ' + payloads.length + ' payloads...\\n';
        prog.style.width = '0%';
        for (let i = 0; i < payloads.length; i++) {{
            try {{
                const r = await fetch(payloads[i]);
                log.textContent += '[' + (i+1) + '] ' + decodeURIComponent(payloads[i]).slice(0,45) + '\\n      → HTTP ' + r.status + '\\n';
            }} catch(e) {{
                log.textContent += '[' + (i+1) + '] error\\n';
            }}
            prog.style.width = ((i+1) / payloads.length * 100) + '%';
            log.scrollTop = log.scrollHeight;
            await new Promise(res => setTimeout(res, 250));
        }}
        log.textContent += '\\nDone! Watch fast.log for SID 9000033.\\n';
        btn.disabled = false;
        setTimeout(() => {{ prog.style.width = '0%'; }}, 2500);
    }}
    </script>
</body>
</html>"""


@app.route('/ip')
def get_ip():
    client_ip, ip_type = get_client_ip()
    return jsonify({
        'client_ip': client_ip,
        'ip_type': ip_type,
        'x_real_ip': request.headers.get('X-Real-IP'),
        'x_forwarded_for': request.headers.get('X-Forwarded-For'),
        'remote_addr': request.remote_addr,
        'host': request.host,
        'user_agent': request.headers.get('User-Agent'),
    })


@app.route('/health')
def health():
    return jsonify({'status': 'ok'}), 200


# ── 2xx ──────────────────────────────────────────────────────────────────────

@app.route('/201')
def e201():
    return make_error_page(
        201, 'Created',
        'The request has been fulfilled and a new resource has been created.',
        ['POST to /users created a new user', 'File upload completed successfully',
         'Resource URI returned in the Location header'],
        '#2e7d32', '#4CAF50 0%, #2e7d32 100%', '#e8f5e9'
    )


@app.route('/204')
def e204():
    return '', 204


# ── 3xx ──────────────────────────────────────────────────────────────────────

@app.route('/301')
def e301():
    return make_error_page(
        301, 'Moved Permanently',
        'The requested resource has been permanently moved to a new URL.',
        ['Domain changed permanently', 'HTTP → HTTPS migration',
         'URL restructure — search engines update their index'],
        '#00695c', '#26a69a 0%, #00695c 100%', '#e0f2f1'
    )


@app.route('/302')
def e302():
    return make_error_page(
        302, 'Found',
        'The requested resource temporarily resides at a different URI.',
        ['Temporary maintenance redirect', 'A/B testing routing',
         'Login redirect before accessing protected page'],
        '#00838f', '#26c6da 0%, #00838f 100%', '#e0f7fa'
    )


@app.route('/307')
def e307():
    return make_error_page(
        307, 'Temporary Redirect',
        'Like 302, but the HTTP method must not change on redirect.',
        ['POST must remain POST after redirect', 'API endpoint temporarily moved',
         'Stricter than 302 — method and body are preserved'],
        '#006064', '#00bcd4 0%, #006064 100%', '#e0f7fa'
    )


@app.route('/308')
def e308():
    return make_error_page(
        308, 'Permanent Redirect',
        'Like 301, but the HTTP method must not change on redirect.',
        ['API endpoint permanently moved', 'POST must remain POST after permanent redirect',
         'Preferred over 301 when method preservation is required'],
        '#004d40', '#009688 0%, #004d40 100%', '#e0f2f1'
    )


# ── 4xx ──────────────────────────────────────────────────────────────────────

@app.route('/400')
def e400():
    return make_error_page(
        400, 'Bad Request',
        'The server cannot process the request due to client-side syntax errors.',
        ['Malformed request syntax', 'Invalid request message framing',
         'Missing required parameters', 'Invalid JSON body'],
        '#e65100', '#ff9800 0%, #e65100 100%', '#fff3e0'
    )


@app.route('/401')
def e401():
    return make_error_page(
        401, 'Unauthorized',
        'Authentication is required and has failed or has not been provided.',
        ['Missing Authorization header', 'Expired or invalid token',
         'Invalid API key', 'Session expired'],
        '#c62828', '#f44336 0%, #c62828 100%', '#ffebee'
    )


@app.route('/403')
def e403():
    return make_error_page(
        403, 'Forbidden',
        'The server understood the request but refuses to authorize it.',
        ['Insufficient user permissions', 'IP address blocked',
         'Resource access policy violation', 'Admin-only endpoint accessed by regular user'],
        '#6a1b9a', '#9c27b0 0%, #6a1b9a 100%', '#f3e5f5'
    )


@app.route('/404')
def e404():
    return make_error_page(
        404, 'Not Found',
        'The server cannot find the requested resource.',
        ['URL path does not exist', 'Resource was deleted',
         'Typo in the URL', 'Endpoint not registered'],
        '#1565c0', '#2196F3 0%, #1565c0 100%', '#e3f2fd'
    )


@app.route('/405')
def e405():
    return make_error_page(
        405, 'Method Not Allowed',
        'The request method is not supported for the requested resource.',
        ['Using GET on a POST-only endpoint', 'DELETE not allowed on this resource',
         'PUT sent to a read-only endpoint'],
        '#bf360c', '#ff5722 0%, #bf360c 100%', '#fbe9e7'
    )


@app.route('/408')
def e408():
    return make_error_page(
        408, 'Request Timeout',
        'The server timed out waiting for the request to be sent.',
        ['Client took too long to send the full request', 'Slow network or high latency',
         'Large payload upload stalled mid-transfer', 'Server keep-alive timeout reached'],
        '#4e342e', '#795548 0%, #4e342e 100%', '#efebe9'
    )


@app.route('/409')
def e409():
    return make_error_page(
        409, 'Conflict',
        'The request conflicts with the current state of the server.',
        ['Duplicate resource (same username/ID already exists)', 'Concurrent edit conflict',
         'Version mismatch in optimistic locking', 'Deleting a resource that has dependents'],
        '#37474f', '#607d8b 0%, #37474f 100%', '#eceff1'
    )


@app.route('/410')
def e410():
    return make_error_page(
        410, 'Gone',
        'The resource has been permanently deleted and will not return.',
        ['Resource intentionally removed', 'Deprecated API endpoint shut down',
         'Content removed by owner', 'Stronger signal than 404 — clients should not retry'],
        '#455a64', '#78909c 0%, #455a64 100%', '#eceff1'
    )


@app.route('/422')
def e422():
    return make_error_page(
        422, 'Unprocessable Entity',
        'The request is well-formed but contains semantic errors.',
        ['Validation error on form fields (e.g. invalid email format)',
         'Required field present but empty', 'Value out of allowed range',
         'Business logic constraint violated'],
        '#880e4f', '#e91e63 0%, #880e4f 100%', '#fce4ec'
    )


@app.route('/429')
def e429():
    return make_error_page(
        429, 'Too Many Requests',
        'The user has sent too many requests in a given amount of time (rate limiting).',
        ['API rate limit exceeded', 'Brute-force protection triggered',
         'DDoS mitigation in effect', 'Check Retry-After header for cooldown duration'],
        '#b71c1c', '#e53935 0%, #b71c1c 100%', '#ffebee'
    )


@app.route('/451')
def e451():
    return make_error_page(
        451, 'Unavailable For Legal Reasons',
        'Access is denied due to a legal demand (censorship, court order, DMCA).',
        ['Government-ordered content block', 'DMCA takedown notice received',
         'GDPR compliance restriction', 'Court injunction preventing access'],
        '#212121', '#424242 0%, #212121 100%', '#f5f5f5'
    )


# ── 5xx ──────────────────────────────────────────────────────────────────────

@app.route('/500')
def e500():
    return make_error_page(
        500, 'Internal Server Error',
        'The server encountered an unexpected condition that prevented it from fulfilling the request.',
        ['Unhandled exception in server code', 'Database connection failure',
         'Out-of-memory error', 'Misconfigured server environment'],
        '#b71c1c', '#c62828 0%, #7f0000 100%', '#ffebee'
    )


@app.route('/501')
def e501():
    return make_error_page(
        501, 'Not Implemented',
        'The server does not support the functionality required to fulfill the request.',
        ['HTTP method not recognized or supported by the server',
         'Feature planned but not yet built', 'Unsupported Content-Type in request'],
        '#ad1457', '#c2185b 0%, #880e4f 100%', '#fce4ec'
    )


@app.route('/502')
def e502():
    return make_error_page(
        502, 'Bad Gateway',
        'The server received an invalid response from an upstream server.',
        ['Upstream server crashed or is restarting', 'Proxy received a corrupted response',
         'Backend service is down', 'Nginx cannot reach the app container'],
        '#c62828', '#d32f2f 0%, #7f0000 100%', '#ffebee'
    )


@app.route('/503')
def e503():
    return make_error_page(
        503, 'Service Unavailable',
        'The server is temporarily unable to handle requests.',
        ['Server overloaded with traffic', 'Scheduled maintenance window',
         'All worker processes are busy', 'Circuit breaker open due to downstream failure'],
        '#6a1b9a', '#7b1fa2 0%, #4a148c 100%', '#f3e5f5'
    )


@app.route('/504')
def e504():
    return make_error_page(
        504, 'Gateway Timeout',
        'The server did not receive a timely response from an upstream server.',
        ['Upstream service too slow to respond', 'Database query timed out',
         'Microservice not responding in time', 'Network partition between proxy and backend'],
        '#4a148c', '#6a1b9a 0%, #311b92 100%', '#ede7f6'
    )


# ── catch-all ─────────────────────────────────────────────────────────────────

@app.errorhandler(404)
def catch_not_found(e):
    return make_error_page(
        404, 'Not Found',
        'The server cannot find the requested resource.',
        ['URL path does not exist', 'Typo in the URL', 'Endpoint not registered on this server'],
        '#1565c0', '#2196F3 0%, #1565c0 100%', '#e3f2fd'
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
