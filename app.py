from flask import Flask, request, jsonify
import re

app = Flask(__name__)

MESES_AÑO = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

def obtener_cumpleanos():
    registros = []
    try:
        with open("cumpleanos.txt", "r", encoding="utf-8") as f:
            for i, linea in enumerate(f.readlines()):
                if " | " in linea:
                    p = linea.strip().split(" | ")
                    registros.append({
                        "id": i, 
                        "nom": p[0].split(": ")[1], 
                        "mes": p[3].split(": ")[1].split(" de ")[1],
                        "dia": p[3].split(": ")[1].split(" de ")[0],
                        "tel": p[1].split(": ")[1],
                        "cor": p[2].split(": ")[1]
                    })
    except FileNotFoundError: pass
    return registros

@app.route("/")
def home():
    cumples = obtener_cumpleanos()
    html_regs = ""
    
    if not cumples:
        html_regs = "<p style='text-align:center; color:#94a3b8; font-style:italic;'>Aún no hay compañeros registrados.</p>"
    else:
        for m in MESES_AÑO:
            cumples_mes = [c for c in cumples if c["mes"] == m]
            if cumples_mes:
                html_regs += f'<h3 style="color:#ea580c; font-size:16px; margin:15px 0 10px 5px; border-bottom:1px solid #fed7aa; padding-bottom:4px; text-align:left;">📅 {m}</h3>'
                for c in cumples_mes:
                    html_regs += f"""
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; padding:12px; border-radius:16px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                        <div style="text-align:left;">
                            <strong style="font-size:15px; color:#333;">{c['nom']}</strong><br>
                            <span style="color:#6d28d9; font-size:14px; font-weight:500;">🎉 Día {c['dia']}</span>
                        </div>
                        <button onclick="eliminarRegistro({c['id']})" style="background:none; border:none; cursor:pointer; font-size:16px; padding:4px;">❌</button>
                    </div>
                    """

    return f"""<!DOCTYPE html>
    <html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Junta Boston</title>
    <style>
    *{{ margin:0; padding:0; box-sizing:border-box; font-family:sans-serif; }}
    body{{ min-height:100vh; padding:15px; display:flex; flex-direction:column; align-items:center; background:linear-gradient(135deg, #faf5ff, #fff7ed); }}
    .card{{ width:100%; max-width:500px; background:#ffffff; border-radius:28px; overflow:hidden; box-shadow:0 15px 35px rgba(0,0,0,.08); margin-bottom:25px; padding:25px; }}
    .form-group{{ margin-bottom:15px; }}
    label{{ display:block; margin-bottom:6px; font-weight:600; color:#475569; font-size:14px; }}
    input, select{{ width:100%; padding:12px; border:2px solid #e2e8f0; border-radius:14px; font-size:16px; }}
    .row{{ display:grid; grid-template-columns:1fr 1fr; gap:15px; }}
    button.submit{{ width:100%; padding:14px; border:none; border-radius:14px; background:linear-gradient(90deg, #8b5cf6, #f97316); color:white; font-size:16px; font-weight:600; cursor:pointer; }}
    </style></head>
    <body>
    <div class="card">
        <div style="text-align:center; margin-bottom:20px;">
            <div style="width: 70px; height: 70px; background: #ea580c; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 12px auto; box-shadow: 0 4px 12px rgba(234,88,12,0.2);">
                <span style="color: white; font-family: sans-serif; font-weight: bold; font-size: 24px; letter-spacing: 1px;">DC</span>
            </div>
            <div style="font-size:12px; font-weight:700; color:#ea580c; letter-spacing:1px; font-family:sans-serif;">DEFENSA CIVIL COLOMBIANA</div>
            <h1 style="color:#6d28d9; font-size:26px; font-family:sans-serif; margin-top:5px;">Registro de Cumpleaños</h1>
            <div style="color:#64748b; font-family:sans-serif;">Junta Boston</div>
        </div>
        <form id="cumpleForm">
            <div class="form-group"><label>Nombre completo</label><input type="text" id="nombre" required></div>
            <!-- pattern="[0-9]*" e inputmode="numeric" fuerzan el teclado numérico en el celular -->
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
        <h2 style="color:#6d28d9; font-size:20px; margin-bottom:15px; text-align:center;">📅 Calendario de la Junta</h2>
        <div id="lista">{html_regs}</div>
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
    </script></body></html>"""

@app.route("/guardar", methods=["POST"])
def guardar_datos():
    d = request.get_json()
    
    # REGLA 1: Convertir nombres a formato título (Ej: "mariana gomez" -> "Mariana Gomez")
    nombre_limpio = d['nombre'].strip().title()
    
    # REGLA 2: Convertir correo completamente a minúsculas
    correo_limpio = d['correo'].strip().lower()
    
    # REGLA 3: Filtrar teléfono para dejar estrictamente solo números
    telefono_crudo = d['telefono'].strip()
    telefono_limpio = "".join(re.findall(r'\\d+', telefono_crudo)) if telefono_crudo != "N/A" else "N/A"
    if not telefono_limpio: telefono_limpio = "N/A"

    with open("cumpleanos.txt", "a", encoding="utf-8") as f:
        f.write(f"Nombre: {nombre_limpio} | Tel: {telefono_limpio} | Correo: {correo_limpio} | Cumpleaños: {d['dia']} de {d['mes']}\n")
    return jsonify({"status": "ok"})

@app.route("/eliminar", methods=["POST"])
def eliminar_datos():
    datos = request.get_json()
    id_del = datos.get("id")
    clave_recibida = datos.get("clave")
    
    if clave_recibida != "boston123":
        return jsonify({"status": "error", "mensaje": "Clave incorrecta"}), 403

    try:
        with open("cumpleanos.txt", "r", encoding="utf-8") as f: lineas = f.readlines()
        with open("cumpleanos.txt", "w", encoding="utf-8") as f:
            for i, l in enumerate(lineas):
                if i != id_del: f.write(l)
        return jsonify({"status": "ok"})
    except: return jsonify({"status": "error"}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=10000)
