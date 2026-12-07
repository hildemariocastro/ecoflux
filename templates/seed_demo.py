import sqlite3
from datetime import datetime, timezone
import bcrypt

DB_PATH = "database.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Garante coluna status em reportes_zeladoria
colunas = [r["name"] for r in cur.execute("PRAGMA table_info(reportes_zeladoria)").fetchall()]
if "status" not in colunas:
    cur.execute("ALTER TABLE reportes_zeladoria ADD COLUMN status TEXT DEFAULT 'Aberto'")

contas_demo = [
    ("Ana Clara Souza", "ana.demo@ufrpe.br", "Demo@123", "1999-04-12", "Agronomia", 60),
    ("Lucas Ferreira", "lucas.demo@ufrpe.br", "Demo@123", "2001-08-22", "Zootecnia", 30),
    ("Marina Oliveira", "marina.demo@ufrpe.br", "Demo@123", "2000-11-05", "Medicina Veterinária", 20),
]

for nome, email, senha, nasc, curso, _ in contas_demo:
    existe = cur.execute("SELECT id FROM usuarios WHERE email = ?", (email,)).fetchone()
    if not existe:
        h = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cur.execute("""
            INSERT INTO usuarios (nome, email, senha_hash, data_nasc, curso, saldo_pontos)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (nome, email, h, nasc, curso))

conn.commit()

pev_sala = cur.execute("SELECT id FROM pontos_descarte WHERE qr_token = 'ECO-SALA-01'").fetchone()
pev_bsi = cur.execute("SELECT id FROM pontos_descarte WHERE qr_token = 'ECO-BSI-02'").fetchone()
p1 = pev_sala["id"] if pev_sala else 1
p2 = pev_bsi["id"] if pev_bsi else 1

agora = datetime.now(timezone.utc).isoformat()

# Insere descartes de exemplo se ainda não houver para as contas demo
descartes_alvo = [
    ("ana.demo@ufrpe.br", p1, "PLASTICO", 6),      # 60 pts, 6 descartes, 1 PEV
    ("lucas.demo@ufrpe.br", p2, "VIDRO", 3),        # 30 pts, 3 descartes, 1 PEV
    ("marina.demo@ufrpe.br", p1, "PAPEL", 2),       # 20 pts, 2 descartes, 1 PEV
]

for email, ponto_id, tipo, qtd in descartes_alvo:
    u = cur.execute("SELECT id FROM usuarios WHERE email = ?", (email,)).fetchone()
    if not u:
        continue
    ja_tem = cur.execute("SELECT COUNT(*) as c FROM descartes WHERE usuario_id = ?", (u["id"],)).fetchone()["c"]
    if ja_tem == 0:
        for i in range(qtd):
            cur.execute("""
                INSERT INTO descartes (usuario_id, ponto_id, tipo_residuo, foto_url, pontos_ganhos, data_hora)
                VALUES (?, ?, ?, 'demo.jpg', 10, ?)
            """, (u["id"], ponto_id, tipo, agora))
        cur.execute("UPDATE usuarios SET saldo_pontos = ? WHERE id = ?", (qtd * 10, u["id"]))

# Insere 1 chamado de exemplo se a tabela estiver vazia
if cur.execute("SELECT COUNT(*) as c FROM reportes_zeladoria").fetchone()["c"] == 0:
    u_ana = cur.execute("SELECT id FROM usuarios WHERE email = 'ana.demo@ufrpe.br'").fetchone()
    uid = u_ana["id"] if u_ana else None
    cur.execute("""
        INSERT INTO reportes_zeladoria (usuario_id, ponto_id, tipo_problema, status, data_reporte)
        VALUES (?, ?, 'Lixeira / contentor cheio', 'Aberto', '07/12/2026 14:00 UTC')
    """, (uid, p1))

conn.commit()
conn.close()
print("Dados de demonstração preparados com sucesso! Senha das contas demo: Demo@123")
