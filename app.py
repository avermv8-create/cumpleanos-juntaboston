from flask import Flask, request, jsonify, Response
import psycopg2
import re
import os
import csv
import io

app = Flask(__name__)

# URL de conexión a la base de datos PostgreSQL de Render
DATABASE_URL = os.environ.get('DATABASE_URL', "postgresql://mariana:BaeYxgeNHZJAYfee9syIbSfwyUcp2Tql@https://render.com")

MESES_AÑO = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

def conectar_db():
    return psycopg2.connect(DATABASE_URL, sslmode='require')

def inicializar_tabla():
    try:
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cumpleanos (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(100),
                telefono VARCHAR(30),
                correo VARCHAR(100),
                mes VARCHAR(20),
                dia VARCHAR(5)
            );
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Error al inicializar la tabla:", e)

inicializar_tabla()

def obtener_cumpleanos():
    registros = []
    try:
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, telefono, correo, mes, dia FROM cumpleanos ORDER BY CAST(dia AS INTEGER) ASC;")
        filas = cursor.fetchall()
        for f in filas:
            registros.append({
                "id": f[0], "nom": f[1], "tel": f[2], "cor": f[3], "mes": f[4], "dia": f[5]
            })
        cursor.close()
        conn.close()
    except Exception as e:
        print("Error al leer la base de datos:", e)
    return registros

@app.route("/")
def home():
    cumples = obtener_cumpleanos()
    total_registrados = len(cumples)
    html_regs = ""

    if not cumples:
        html_regs = "<p style='text-align:center; color:#94a3b8; font-style:italic;'>Aún no hay compañeros registrados.</p>"
    else:
        for m in MESES_AÑO:
            cumples_mes = [c for c in cumples if c["mes"] == m]
            if cumples_mes:
                html_regs += f'<h3 style="color:#ea580c; font-size:16px; margin:15px 0 10px 5px; border-bottom:1px solid #fed7aa; padding-bottom:4px; text-align:left;">🎉 {m}</h3>'
                for c in cumples_mes:
                    html_regs += f"""
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; padding:12px; border-radius:16px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                        <div style="text-align:left;">
                            <strong style="font-size:15px; color:#333;">{c['nom']}</strong><br>
                            <span style="color:#6d28d9; font-size:14px; font-weight:500;">🧁 Día {c['dia']}</span>
                        </div>
                        <button onclick="eliminarRegistro({c['id']})" style="background:none; border:none; cursor:pointer; font-size:16px; padding:4px;">❌</button>
                    </div>
                    """

    return f"""<!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Junta Boston</title>
        <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://w3.org viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📅</text></svg>">
        <style>
            *{{ margin:0; padding:0; box-sizing:border-box; font-family:sans-serif; }}
            body{{ min-height:100vh; padding:15px; display:flex; flex-direction:column; align-items:center; background:linear-gradient(135deg, #faf5ff, #fff7ed); }}
            .card{{ width:100%; max-width:500px; background:#ffffff; border-radius:28px; overflow:hidden; box-shadow:0 15px 35px rgba(0,0,0,.08); margin-bottom:25px; padding:25px; }}
            .form-group{{ margin-bottom:15px; }}
            label{{ display:block; margin-bottom:6px; font-weight:600; color:#475569; font-size:14px; text-align:left; }}
            input, select{{ width:100%; padding:12px; border:2px solid #e2e8f0; border-radius:14px; font-size:16px; box-sizing:border-box; }}
            .row{{ display:grid; grid-template-columns:1fr 1fr; gap:15px; }}
            button.submit{{ width:100%; padding:14px; border:none; border-radius:14px; background:linear-gradient(90deg, #8b5cf6, #f97316); color:white; font-size:16px; font-weight:600; cursor:pointer; margin-top:10px; }}
            button.excel{{ width:100%; padding:10px; border:2px solid #28a745; border-radius:12px; background:white; color:#28a745; font-size:14px; font-weight:600; cursor:pointer; margin-top:15px; display:flex; align-items:center; justify-content:center; gap:8px; }}
            button.excel:active{{ background:#e8f5e9; }}
        </style>
    </head>
    <body>
    <div class="card">
        <div style="text-align:center; margin-bottom:20px;">
            <div style="width: 70px; height: 70px; background: #ea580c; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 12px auto; box-shadow: 0 4px 12px rgba(234,88,12,0.2); border:none;">
                <span style="color: white; font-weight: bold; font-size: 24px; letter-spacing: 1px;">DCC</span>
            </div>
            <div style="font-size:12px; font-weight:700; color:#ea580c; letter-spacing:1px;">DEFENSA CIVIL COLOMBIANA</div>
            <h1 style="color:#6d28d9; font-size:26px; margin-top:5px;">Registro de Cumpleaños</h1>
            <div style="color:#64748b;">Junta Boston</div>
        </div>
        <form id="cumpleForm">
            <div class="form-group"><label>Nombre completo</label><input type="text" id="nombre" required></div>
            <div class="form-group"><label>Teléfono</label><input type="tel" id="telefono" pattern="[0-9]*" inputmode="numeric" placeholder="Solo números"></div>
            <div class="form-group"><label>Correo electrónico</label><input type="email" id="correo"></div>
            <div class="row">
                <div class="form-group"><label>Mes</label><select id="mes" required><option value="">Seleccionar</option><option>Enero</option><option>Febrero</option><option>Marzo</option><option>Abril</option><option>Mayo</option><option>Junio</option><option>Julio</option><option>Agosto</option><option>Septiembre</option><option>Octubre</option><option>Noviembre</option><option>Diciembre</option></select></div>
                <div class="form-group"><label>Día</label><select id="dia" required><option value="">Seleccionar</option></select></div>
            </div>
            <button type="submit" class="submit">Guardar Registro</button>
        </form>
    </div>
    <div class="card">
        <h2 style="color:#6d28d9; font-size:20px; text-align:center;">📅 Calendario ({total_registrados} Registrados)</h2>
        <button class="excel" onclick="exportarExcel()">🟢 Exportar a Excel (.csv)</button>
        <div id="lista" style="margin-top:15px;">{html_regs}</div>
    </div>
    <script>
    const selDia = document.getElementById('dia');
    for(let i=1; i<=31; i++){{ const op = document.createElement('option'); op.value = i; op.textContent = i; selDia.appendChild(op); }}
    
    document.getElementById('cumpleForm').addEventListener('submit', function(e){{
        e.preventDefault();
        fetch('/guardar', {{
            method: 'POST',
            headers: {{ 'Content-Type': 'application/json' }},
            body: JSON.stringify({{
                nombre: document.getElementById('nombre').value,
                telefono: document.getElementById('telefono').value || 'N/A',
                correo: document.getElementById('correo').value || 'N/A',
                mes: document.getElementById('mes').value,
                dia: document.getElementById('dia').value
            }})
        }}).then(() => window.location.reload());
    }});

    function eliminarRegistro(id) {{
        const clave = prompt("🔐 Función de Administración\\nPor favor introduce la contraseña para eliminar:");
        if (clave === null) return;
        
        fetch('/eliminar', {{
            method: 'POST',
            headers: {{ 'Content-Type': 'application/json' }},
            body: JSON.stringify({{ id: id, clave: clave }})
        }})
        .then(response => response.json())
        .then(data => {{
            if(data.status === 'ok') {{
                window.location.reload();
            }} else {{
                alert("❌ Contraseña incorrecta. Acceso denegado.");
            }}
        }});
    }}

    function exportarExcel() {{
        const clave = prompt("🔐 Descarga de Datos\\nIntroduce la contraseña de administración para exportar:");
        if (clave === null) return;
        window.location.href = "/exportar?clave=" + encodeURIComponent(clave);
    }}
    </script></body></html>"""

@app.route("/guardar", methods=["POST"])
def guardar_datos():
    d = request.get_json()
    nombre_limpio = d['nombre'].strip().title()
    correo_limpio = d['correo'].strip().lower()
    telefono_crudo = d['telefono'].strip()
    telefono_limpio = "".join(re.findall(r'\d+', telefono_crudo)) if telefono_crudo != "N/A" else "N/A"
    if not telefono_limpio: telefono_limpio = "N/A"

    try:
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO cumpleanos (nombre, telefono, correo, mes, dia) VALUES (%s, %s, %s, %s, %s);",
            (nombre_limpio, telefono_limpio, correo_limpio, d['mes'], d['dia'])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as e:
        print("Error al guardar:", e)
        return jsonify({"status": "error"}), 500

@app.route("/eliminar", methods=["POST"])
def eliminar_datos():
    datos = request.get_json()
    id_del = datos.get("id")

@app.route("/exportar", methods=["GET"])
def exportar_datos():
    if request.args.get("clave") != "boston123": return "❌ Clave incorrecta.", 403
    cumples = obtener_cumpleanos(); si = io.StringIO(); cw = csv.writer(si, delimiter=';')
    cw.writerow(["Nombre Completo", "Telefono", "Correo Electronico", "Mes Cumpleanos", "Dia"])
    for c in cumples: cw.writerow([c["nom"], c["tel"], c["cor"], c["mes"], c["dia"]])
    out = make_response(si.getvalue().encode('utf-8-sig'))
    out.headers["Content-Disposition"] = "attachment; filename=cumpleanos_junta_boston.csv"
    out.headers["Content-type"] = "text/csv"
    return out

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=10000)
