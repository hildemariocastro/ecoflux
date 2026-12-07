import os
import math
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import bcrypt

app = Flask(__name__)
app.secret_key = "ecoflux_ufrpe_secret_key_prod_safe"
<<<<<<< HEAD
app.config["SESSION_COOKIE_SECURE"] = False
=======
app.config["SESSION_COOKIE_SECURE"] = False  
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

<<<<<<< HEAD
=======
# Tabela de Pontuação Uniforme (10 pontos fixos para qualquer resíduo)
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
PONTUACAO_RESIDUOS = {
    "VIDRO": 10,
    "PLASTICO": 10,
    "METAL": 10,
    "PAPEL": 10,
    "ORGANICO": 10
}

<<<<<<< HEAD
FATORES_IMPACTO = {
    "VIDRO": {"kg_item": 0.25, "co2_kg": 0.15, "decomposicao": "> 1.000 anos"},
    "PLASTICO": {"kg_item": 0.03, "co2_kg": 0.06, "decomposicao": "Até 400 anos"},
    "METAL": {"kg_item": 0.02, "co2_kg": 0.18, "decomposicao": "100 a 200 anos"},
    "PAPEL": {"kg_item": 0.05, "co2_kg": 0.09, "decomposicao": "3 a 6 meses"},
    "ORGANICO": {"kg_item": 0.20, "co2_kg": 0.12, "decomposicao": "Algumas semanas"}
}

STATUS_CHAMADOS = ("Aberto", "Em andamento", "Resolvido")

BADGES = [
    {
        "codigo": "PRIMEIRO_PASSO",
        "titulo": "Primeiro Passo",
        "descricao": "Realizou o 1º descarte homologado no campus.",
        "tag": "Início"
    },
    {
        "codigo": "HABITO_3",
        "titulo": "Constância Verde",
        "descricao": "Completou 3 descartes válidos na plataforma.",
        "tag": "Frequência"
    },
    {
        "codigo": "ECO_50",
        "titulo": "Guardião da UFRPE",
        "descricao": "Acumulou 50 pontos ou mais em descartes.",
        "tag": "Pontuação"
    },
    {
        "codigo": "MULTI_PEV_2",
        "titulo": "Explorador de PEVs",
        "descricao": "Descartou em 2 ou mais Pontos de Entrega diferentes.",
        "tag": "Território"
    },
    {
        "codigo": "ECO_100",
        "titulo": "Lenda Sustentável",
        "descricao": "Alcançou 100 pontos ou mais na liderança.",
        "tag": "Elite"
    }
]

GUIA_RESIDUOS = [
    {
        "codigo": "PLASTICO",
        "nome": "Plástico",
        "cor": "#D9534F",
        "decomposicao": "Até 400 anos",
        "dica_rapida": "Enxágue leve para tirar restos de bebida ou comida e amasse garrafas PET.",
        "pode": ["Garrafas PET", "Copos e potes limpos", "Embalagens plásticas rígidas", "Sacolas limpas"],
        "nao_pode": ["Embalagens engorduradas de marmita", "Cabos de panela", "Espumas e acrílicos"]
    },
    {
        "codigo": "PAPEL",
        "nome": "Papel e Papelão",
        "cor": "#337AB7",
        "decomposicao": "3 a 6 meses",
        "dica_rapida": "Mantenha seco e desmonte caixas de papelão para ocupar menos espaço no PEV.",
        "pode": ["Cadernos, folhas e provas", "Caixas de papelão", "Revistas e jornais", "Sacos de papel"],
        "nao_pode": ["Papel engordurado ou sujo de comida", "Papel higiênico/guardanapo usado", "Fotografias e papel carbono"]
    },
    {
        "codigo": "VIDRO",
        "nome": "Vidro",
        "cor": "#2E7D32",
        "decomposicao": "> 1.000 anos",
        "dica_rapida": "Cacos cortantes devem ir embalados em jornal ou caixa resistente para proteger a zeladoria.",
        "pode": ["Garrafas de vidro", "Potes de conserva", "Frascos íntegros"],
        "nao_pode": ["Espelhos, lâmpadas e cerâmicas", "Vidros temperados de box/janela", "Copos quebrados sem proteção"]
    },
    {
        "codigo": "METAL",
        "nome": "Metal",
        "cor": "#E09F1F",
        "decomposicao": "100 a 200 anos",
        "dica_rapida": "Latinhas de alumínio e aço limpas têm alto valor de reciclagem no campus.",
        "pode": ["Latinhas de alumínio", "Latas de alimentos lavadas", "Tampas metálicas"],
        "nao_pode": ["Pilhas e baterias comuns (ponto específico)", "Aerossóis pressurizados", "Esponjas de aço sujas"]
    },
    {
        "codigo": "ORGANICO",
        "nome": "Orgânico",
        "cor": "#6D4C41",
        "decomposicao": "Algumas semanas",
        "dica_rapida": "Evite misturar plásticos ou metais para não contaminar a compostagem/tratamento.",
        "pode": ["Cascas de frutas e legumes", "Borra de café e sachês de chá", "Restos vegetais sem óleo excessivo"],
        "nao_pode": ["Carnes, laticínios e óleos pesados", "Fezes de animais", "Embalagens plásticas"]
    }
]


def calcular_impacto_usuario(conn, usuario_id):
    rows = conn.execute("""
        SELECT tipo_residuo, COUNT(*) as qtd
        FROM descartes
        WHERE usuario_id = ?
        GROUP BY tipo_residuo
    """, (usuario_id,)).fetchall()

    total_itens = 0
    total_kg = 0.0
    total_co2 = 0.0
    por_tipo = {}

    for r in rows:
        tipo = (r["tipo_residuo"] or "").upper()
        qtd = r["qtd"] or 0
        fator = FATORES_IMPACTO.get(tipo, {"kg_item": 0.05, "co2_kg": 0.08})
        kg = round(qtd * fator["kg_item"], 2)
        co2 = round(qtd * fator["co2_kg"], 2)

        total_itens += qtd
        total_kg += kg
        total_co2 += co2
        por_tipo[tipo] = {"qtd": qtd, "kg": kg, "co2_kg": co2}

    return {
        "total_itens": total_itens,
        "total_kg": round(total_kg, 2),
        "total_co2_kg": round(total_co2, 2),
        "por_tipo": por_tipo
    }


def calcular_impacto_campus(conn):
    rows = conn.execute("""
        SELECT tipo_residuo, COUNT(*) as qtd
        FROM descartes
        GROUP BY tipo_residuo
    """).fetchall()

    total_descartes = 0
    total_kg = 0.0
    total_co2 = 0.0

    for r in rows:
        tipo = (r["tipo_residuo"] or "").upper()
        qtd = r["qtd"] or 0
        fator = FATORES_IMPACTO.get(tipo, {"kg_item": 0.05, "co2_kg": 0.08})
        total_descartes += qtd
        total_kg += qtd * fator["kg_item"]
        total_co2 += qtd * fator["co2_kg"]

    return {
        "total_descartes": total_descartes,
        "total_kg": round(total_kg, 2),
        "total_co2_kg": round(total_co2, 2)
    }


def avaliar_e_salvar_badges(conn, usuario_id):
    user = conn.execute("SELECT saldo_pontos FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not user:
        return []

    total_descartes = conn.execute(
        "SELECT COUNT(*) AS qtd FROM descartes WHERE usuario_id = ?", (usuario_id,)
    ).fetchone()["qtd"]

    total_pevs = conn.execute(
        "SELECT COUNT(DISTINCT ponto_id) AS qtd FROM descartes WHERE usuario_id = ?", (usuario_id,)
    ).fetchone()["qtd"]

    ja_tem = {
        row["codigo_badge"]
        for row in conn.execute(
            "SELECT codigo_badge FROM conquistas_usuario WHERE usuario_id = ?", (usuario_id,)
        ).fetchall()
    }

    desbloqueadas = []
    condicoes = {
        "PRIMEIRO_PASSO": total_descartes >= 1,
        "HABITO_3": total_descartes >= 3,
        "ECO_50": (user["saldo_pontos"] or 0) >= 50,
        "MULTI_PEV_2": total_pevs >= 2,
        "ECO_100": (user["saldo_pontos"] or 0) >= 100,
    }

    agora_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M")
    for badge in BADGES:
        cod = badge["codigo"]
        if condicoes.get(cod) and cod not in ja_tem:
            conn.execute("""
                INSERT INTO conquistas_usuario (usuario_id, codigo_badge, data_desbloqueio)
                VALUES (?, ?, ?)
            """, (usuario_id, cod, agora_str))
            desbloqueadas.append(badge)

    return desbloqueadas


def obter_badges_usuario(conn, usuario_id):
    avaliar_e_salvar_badges(conn, usuario_id)
    rows = conn.execute("""
        SELECT codigo_badge, data_desbloqueio
        FROM conquistas_usuario
        WHERE usuario_id = ?
    """, (usuario_id,)).fetchall()
    desbloqueados_map = {r["codigo_badge"]: r["data_desbloqueio"] for r in rows}

    resultado = []
    for b in BADGES:
        cod = b["codigo"]
        resultado.append({
            **b,
            "desbloqueada": cod in desbloqueados_map,
            "data_desbloqueio": desbloqueados_map.get(cod)
        })
    return resultado


=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

<<<<<<< HEAD

def garantir_coluna_status_reportes(conn):
    colunas = [row["name"] for row in conn.execute("PRAGMA table_info(reportes_zeladoria)").fetchall()]
    if "status" not in colunas:
        conn.execute("ALTER TABLE reportes_zeladoria ADD COLUMN status TEXT DEFAULT 'Aberto'")
        conn.execute("UPDATE reportes_zeladoria SET status = 'Aberto' WHERE status IS NULL OR status = ''")


def init_db():
    conn = get_db()
    cursor = conn.cursor()

=======
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        senha_hash TEXT NOT NULL,
        data_nasc TEXT NOT NULL,
        curso TEXT NOT NULL,
        role TEXT DEFAULT 'ALUNO',
        saldo_pontos INTEGER DEFAULT 0,
        falhas_login INTEGER DEFAULT 0,
        bloqueado_ate TEXT
    )
    """)
<<<<<<< HEAD

=======
    
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pontos_descarte (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        bloco TEXT NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        ativo INTEGER DEFAULT 1,
        qr_token TEXT UNIQUE NOT NULL,
        capacidade_litros INTEGER DEFAULT 200
    )
    """)
<<<<<<< HEAD

=======
    
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS descartes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        ponto_id INTEGER,
        tipo_residuo TEXT NOT NULL,
        foto_url TEXT,
        pontos_ganhos INTEGER NOT NULL,
        data_hora TEXT NOT NULL,
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
        FOREIGN KEY(ponto_id) REFERENCES pontos_descarte(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reportes_zeladoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        ponto_id INTEGER,
        tipo_problema TEXT NOT NULL,
<<<<<<< HEAD
        status TEXT DEFAULT 'Aberto',
=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
        data_reporte TEXT NOT NULL,
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
        FOREIGN KEY(ponto_id) REFERENCES pontos_descarte(id)
    )
    """)
<<<<<<< HEAD
    garantir_coluna_status_reportes(conn)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conquistas_usuario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        codigo_badge TEXT NOT NULL,
        data_desbloqueio TEXT NOT NULL,
        UNIQUE(usuario_id, codigo_badge),
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
    )
    """)
=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f

    cursor.execute("SELECT COUNT(*) as count FROM pontos_descarte")
    if cursor.fetchone()["count"] == 0:
        pevs = [
            ("PEV Sala de Aula - Teste", "Sala de Aula / UFRPE", -8.018179, -34.944376, "ECO-SALA-01", 200),
            ("PEV CEAGRI - Central", "Bloco Central / CEAGRI", -8.01635, -34.95015, "ECO-CEAGRI-01", 240),
            ("PEV BSI - Informática", "Prédio da Computação", -8.01750, -34.94920, "ECO-BSI-02", 200),
            ("PEV RU - Restaurante Universitário", "Refeitório Central", -8.01520, -34.94880, "ECO-RU-03", 400),
            ("PEV Zootecnia", "Departamento de Zootecnia", -8.01890, -34.95210, "ECO-ZOO-04", 180)
        ]
        cursor.executemany("""
            INSERT INTO pontos_descarte (nome, bloco, latitude, longitude, qr_token, capacidade_litros)
            VALUES (?, ?, ?, ?, ?, ?)
        """, pevs)

    conn.commit()
    conn.close()

<<<<<<< HEAD

init_db()


def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371000
=======
init_db()

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371000  # metros
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Por favor, autentique-se para continuar.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
# --- Rotas de Autenticação ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
<<<<<<< HEAD

=======
        
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
        conn = get_db()
        user = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        agora = datetime.now(timezone.utc)

        if user:
            if user["bloqueado_ate"]:
                bloqueio = datetime.fromisoformat(user["bloqueado_ate"])
                if agora < bloqueio:
                    segundos_restantes = int((bloqueio - agora).total_seconds())
                    conn.close()
                    flash(f"Acesso bloqueado por tentativas falhas. Aguarde {segundos_restantes}s.", "danger")
                    return render_template("login.html")

            hash_salvo = user["senha_hash"]
            if isinstance(hash_salvo, str):
                hash_bytes = hash_salvo.encode("utf-8")
            else:
                hash_bytes = bytes(hash_salvo)

            try:
                senha_correta = bcrypt.checkpw(senha.encode("utf-8"), hash_bytes)
            except Exception as e:
                print(f"[ERRO BCRYPT] Falha na comparação: {e}")
                senha_correta = False

            if senha_correta:
                conn.execute("UPDATE usuarios SET falhas_login = 0, bloqueado_ate = NULL WHERE id = ?", (user["id"],))
                conn.commit()
                session["user_id"] = user["id"]
                session["user_nome"] = user["nome"]
                session["user_role"] = user["role"]
                conn.close()
                return redirect(url_for("index"))
            else:
                novas_falhas = user["falhas_login"] + 1
                bloqueado_ate = None
                if novas_falhas >= 3:
                    bloqueado_ate = (agora + timedelta(seconds=30)).isoformat()
                    novas_falhas = 0
                    flash("3 falhas detectadas. Conta temporariamente suspensa por 30s.", "danger")
                else:
                    flash(f"Credenciais inválidas. Falha {novas_falhas} de 3.", "warning")

                conn.execute("UPDATE usuarios SET falhas_login = ?, bloqueado_ate = ? WHERE id = ?",
                           (novas_falhas, bloqueado_ate, user["id"]))
                conn.commit()
                conn.close()
                return render_template("login.html")

        conn.close()
        flash("Usuário não cadastrado.", "danger")
    return render_template("login.html")

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
@app.route("/cadastro", methods=["POST"])
def cadastro():
    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip().lower()
    senha = request.form.get("senha", "")
    data_nasc = request.form.get("data_nasc", "").strip()
    curso = request.form.get("curso", "").strip()

    if not all([nome, email, senha, data_nasc, curso]):
        flash("Preencha todos os campos obrigatórios.", "danger")
        return redirect(url_for("login"))

    senha_hash_str = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO usuarios (nome, email, senha_hash, data_nasc, curso)
            VALUES (?, ?, ?, ?, ?)
        """, (nome, email, senha_hash_str, data_nasc, curso))
        conn.commit()
        flash("Conta registrada com sucesso! Realize o login.", "success")
    except sqlite3.IntegrityError:
        flash("Este e-mail já está registrado na plataforma.", "warning")
    finally:
        conn.close()

    return redirect(url_for("login"))

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
@app.route("/recuperar-senha", methods=["POST"])
def recuperar_senha():
    email = request.form.get("email", "").strip().lower()
    data_nasc = request.form.get("data_nasc", "").strip()
    nova_senha = request.form.get("nova_senha", "")

    conn = get_db()
    user = conn.execute("SELECT * FROM usuarios WHERE email = ? AND data_nasc = ?", (email, data_nasc)).fetchone()

    if user:
        novo_hash_str = bcrypt.hashpw(nova_senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
<<<<<<< HEAD
        conn.execute("UPDATE usuarios SET senha_hash = ?, falhas_login = 0, bloqueado_ate = NULL WHERE id = ?",
=======
        conn.execute("UPDATE usuarios SET senha_hash = ?, falhas_login = 0, bloqueado_ate = NULL WHERE id = ?", 
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
                     (novo_hash_str, user["id"]))
        conn.commit()
        flash("Senha redefinida com sucesso. Acesse com sua nova chave.", "success")
    else:
        flash("Os dados fornecidos não coincidem com o cadastro.", "danger")

    conn.close()
    return redirect(url_for("login"))

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
# --- Rotas da Aplicação ---
@app.route("/")
@login_required
def index():
    conn = get_db()
    user = conn.execute("SELECT saldo_pontos FROM usuarios WHERE id = ?", (session["user_id"],)).fetchone()
<<<<<<< HEAD

=======
    
    # SEGURANÇA: Se a sessão for de um banco antigo deletado, limpa e manda logar de novo
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    if not user:
        conn.close()
        session.clear()
        return redirect(url_for("login"))

    pontos = conn.execute("SELECT * FROM pontos_descarte WHERE ativo = 1").fetchall()
<<<<<<< HEAD
    impacto_campus = calcular_impacto_campus(conn)
    conn.close()
    return render_template(
        "index.html",
        user_pontos=user["saldo_pontos"],
        pevs=[dict(p) for p in pontos],
        impacto_campus=impacto_campus
    )

=======
    conn.close()
    return render_template("index.html", user_pontos=user["saldo_pontos"], pevs=[dict(p) for p in pontos])
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f

@app.route("/descarte")
@login_required
def descarte():
    return render_template("descarte.html")

<<<<<<< HEAD

=======
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
@app.route("/api/processar-descarte", methods=["POST"])
@login_required
def processar_descarte():
    qr_token = request.form.get("qr_token", "").strip()
    tipo_residuo = request.form.get("tipo_residuo", "").strip().upper()
    lat_usuario = request.form.get("latitude", type=float)
    lon_usuario = request.form.get("longitude", type=float)
    foto = request.files.get("foto")

    if not all([qr_token, tipo_residuo, lat_usuario, lon_usuario, foto]):
        return jsonify({"success": False, "message": "Dados incompletos enviados ao servidor."}), 400

    if tipo_residuo not in PONTUACAO_RESIDUOS:
        return jsonify({"success": False, "message": "Tipo de resíduo não catalogado."}), 400

    conn = get_db()
    pev = conn.execute("SELECT * FROM pontos_descarte WHERE qr_token = ? AND ativo = 1", (qr_token,)).fetchone()
<<<<<<< HEAD

=======
    
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
    if not pev:
        conn.close()
        return jsonify({"success": False, "message": "Ponto de Entrega Voluntária não reconhecido."}), 404

    distancia = haversine_distance(lat_usuario, lon_usuario, pev["latitude"], pev["longitude"])
    if distancia > 100:
        conn.close()
        return jsonify({
<<<<<<< HEAD
            "success": False,
=======
            "success": False, 
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
            "message": f"Você está a {int(distancia)}m do PEV. Aproxime-se a menos de 100 m para confirmar o descarte."
        }), 403

    filename = f"{session['user_id']}_{int(datetime.now(timezone.utc).timestamp())}_{foto.filename}"
    caminho_foto = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    foto.save(caminho_foto)

    pontos = PONTUACAO_RESIDUOS[tipo_residuo]
    agora_str = datetime.now(timezone.utc).isoformat()

    conn.execute("""
        INSERT INTO descartes (usuario_id, ponto_id, tipo_residuo, foto_url, pontos_ganhos, data_hora)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (session["user_id"], pev["id"], tipo_residuo, filename, pontos, agora_str))

    conn.execute("UPDATE usuarios SET saldo_pontos = saldo_pontos + ? WHERE id = ?", (pontos, session["user_id"]))
<<<<<<< HEAD
    novas_badges = avaliar_e_salvar_badges(conn, session["user_id"])
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "pontos": pontos,
        "novas_conquistas": [b["titulo"] for b in novas_badges],
        "message": "Descarte homologado com sucesso!"
    })

=======
    conn.commit()
    conn.close()

    return jsonify({"success": True, "pontos": pontos, "message": "Descarte homologado com sucesso!"})
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f

@app.route("/ranking")
@login_required
def ranking():
    conn = get_db()
<<<<<<< HEAD
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conquistas_usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            codigo_badge TEXT NOT NULL,
            data_desbloqueio TEXT NOT NULL,
            UNIQUE(usuario_id, codigo_badge),
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
        )
    """)
    conn.commit()

    user = conn.execute("SELECT saldo_pontos FROM usuarios WHERE id = ?", (session["user_id"],)).fetchone()
    ranking_individual = [
        dict(r) for r in conn.execute("""
            SELECT u.id, u.nome, u.curso, u.saldo_pontos,
                   (SELECT COUNT(*) FROM conquistas_usuario c WHERE c.usuario_id = u.id) as total_badges
            FROM usuarios u
            ORDER BY u.saldo_pontos DESC, u.id ASC
            LIMIT 10
        """).fetchall()
    ]

    ranking_cursos = [
        dict(r) for r in conn.execute("""
            SELECT curso, SUM(saldo_pontos) as total_pontos, COUNT(id) as total_alunos
            FROM usuarios
            GROUP BY curso
            ORDER BY total_pontos DESC
        """).fetchall()
    ]

    maior_curso = max([c["total_pontos"] or 0 for c in ranking_cursos], default=0)
    for c in ranking_cursos:
        pts = c["total_pontos"] or 0
        c["percentual"] = int((pts / maior_curso) * 100) if maior_curso > 0 else 0

    impacto_campus = calcular_impacto_campus(conn)
    conn.close()
    return render_template(
        "ranking.html",
        user_pontos=user["saldo_pontos"] if user else 0,
        individual=ranking_individual,
        cursos=ranking_cursos,
        impacto_campus=impacto_campus,
        usuario_atual_id=session.get("user_id")
    )


@app.route("/perfil", methods=["GET", "POST"])
=======
    ranking_individual = conn.execute("""
        SELECT nome, curso, saldo_pontos 
        FROM usuarios 
        ORDER BY saldo_pontos DESC 
        LIMIT 10
    """).fetchall()

    ranking_cursos = conn.execute("""
        SELECT curso, SUM(saldo_pontos) as total_pontos, COUNT(id) as total_alunos
        FROM usuarios 
        GROUP BY curso 
        ORDER BY total_pontos DESC
    """).fetchall()
    
    conn.close()
    return render_template("ranking.html", individual=ranking_individual, cursos=ranking_cursos)

@app.route("/perfil")
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
@login_required
def perfil():
    conn = get_db()
    user = conn.execute("SELECT * FROM usuarios WHERE id = ?", (session["user_id"],)).fetchone()
<<<<<<< HEAD
    if not user:
        conn.close()
        session.clear()
        return redirect(url_for("login"))

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        curso = request.form.get("curso", "").strip()
        data_nasc = request.form.get("data_nasc", "").strip()
        nova_senha = request.form.get("nova_senha", "").strip()

        if not all([nome, email, curso, data_nasc]):
            flash("Preencha nome, e-mail, curso e data de nascimento.", "danger")
        else:
            try:
                if nova_senha:
                    novo_hash = bcrypt.hashpw(nova_senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                    conn.execute("""
                        UPDATE usuarios
                        SET nome = ?, email = ?, curso = ?, data_nasc = ?, senha_hash = ?
                        WHERE id = ?
                    """, (nome, email, curso, data_nasc, novo_hash, session["user_id"]))
                else:
                    conn.execute("""
                        UPDATE usuarios
                        SET nome = ?, email = ?, curso = ?, data_nasc = ?
                        WHERE id = ?
                    """, (nome, email, curso, data_nasc, session["user_id"]))

                conn.commit()
                session["user_nome"] = nome
                flash("Perfil atualizado com sucesso!", "success")
            except sqlite3.IntegrityError:
                flash("Este e-mail já está em uso por outra conta.", "warning")

        conn.close()
        return redirect(url_for("perfil"))

    historico = conn.execute("""
        SELECT d.*, p.nome as nome_pev
=======
    historico = conn.execute("""
        SELECT d.*, p.nome as nome_pev 
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
        FROM descartes d
        JOIN pontos_descarte p ON d.ponto_id = p.id
        WHERE d.usuario_id = ?
        ORDER BY d.id DESC LIMIT 5
    """, (session["user_id"],)).fetchall()
<<<<<<< HEAD

    impacto = calcular_impacto_usuario(conn, session["user_id"])
    badges = obter_badges_usuario(conn, session["user_id"])
    conn.close()
    return render_template(
        "base.html",
        perfil_view=True,
        user=user,
        user_pontos=user["saldo_pontos"],
        historico=historico,
        impacto=impacto,
        badges=badges
    )


@app.route("/guia")
@login_required
def guia():
    conn = get_db()
    user = conn.execute("SELECT saldo_pontos FROM usuarios WHERE id = ?", (session["user_id"],)).fetchone()
    conn.close()
    return render_template("guia.html", user_pontos=user["saldo_pontos"] if user else 0, residuos=GUIA_RESIDUOS)


@app.route("/manutencao", methods=["GET", "POST"])
@login_required
def manutencao():
    conn = get_db()
    garantir_coluna_status_reportes(conn)

    if request.method == "POST":
        ponto_id = request.form.get("ponto_id", type=int)
        tipo_problema = request.form.get("tipo_problema", "").strip()

        if not ponto_id or not tipo_problema:
            flash("Selecione o PEV e o tipo de ocorrência.", "danger")
        else:
            agora_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
            conn.execute("""
                INSERT INTO reportes_zeladoria (usuario_id, ponto_id, tipo_problema, status, data_reporte)
                VALUES (?, ?, ?, 'Aberto', ?)
            """, (session["user_id"], ponto_id, tipo_problema, agora_str))
            conn.commit()
            flash("Feedback de manutenção registrado para a zeladoria!", "success")
        conn.close()
        return redirect(url_for("manutencao"))

    user = conn.execute("SELECT saldo_pontos FROM usuarios WHERE id = ?", (session["user_id"],)).fetchone()
    pevs = conn.execute("SELECT * FROM pontos_descarte WHERE ativo = 1 ORDER BY nome").fetchall()
    reportes = [
        dict(r) for r in conn.execute("""
            SELECT r.*, p.nome as nome_pev, p.bloco, u.nome as nome_usuario
            FROM reportes_zeladoria r
            JOIN pontos_descarte p ON r.ponto_id = p.id
            LEFT JOIN usuarios u ON r.usuario_id = u.id
            ORDER BY r.id DESC
            LIMIT 20
        """).fetchall()
    ]
    for r in reportes:
        if not r.get("status"):
            r["status"] = "Aberto"

    abertos = sum(1 for r in reportes if r["status"] != "Resolvido")
    resolvidos = sum(1 for r in reportes if r["status"] == "Resolvido")
    conn.close()

    return render_template(
        "manutencao.html",
        user_pontos=user["saldo_pontos"] if user else 0,
        pevs=[dict(p) for p in pevs],
        reportes=reportes,
        contadores={"abertos": abertos, "resolvidos": resolvidos},
        status_opcoes=STATUS_CHAMADOS
    )


@app.route("/manutencao/status/<int:reporte_id>", methods=["POST"])
@login_required
def atualizar_status_manutencao(reporte_id):
    novo_status = request.form.get("status", "").strip()
    if novo_status not in STATUS_CHAMADOS:
        flash("Status inválido.", "danger")
        return redirect(url_for("manutencao"))

    conn = get_db()
    garantir_coluna_status_reportes(conn)
    conn.execute("UPDATE reportes_zeladoria SET status = ? WHERE id = ?", (novo_status, reporte_id))
    conn.commit()
    conn.close()
    flash(f"Chamado atualizado para: {novo_status}.", "success")
    return redirect(url_for("manutencao"))

=======
    conn.close()
    return render_template("base.html", perfil_view=True, user=user, historico=historico)
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f

@app.route("/placas")
def placas():
    conn = get_db()
    pontos = conn.execute("SELECT * FROM pontos_descarte WHERE ativo = 1").fetchall()
    conn.close()
    return render_template("placas.html", pevs=[dict(p) for p in pontos])

<<<<<<< HEAD

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
=======
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
>>>>>>> ef84121685f8797b2682826936f827b1d04c1a3f
