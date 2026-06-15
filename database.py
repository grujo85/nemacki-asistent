import sqlite3

def init_db():
    conn = sqlite3.connect('istorija.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS chat 
                 (id INTEGER PRIMARY KEY, role TEXT, content TEXT)''')
    conn.commit()
    conn.close()

def save_message(role, content):
    conn = sqlite3.connect('istorija.db')
    c = conn.cursor()
    c.execute("INSERT INTO chat (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect('istorija.db')
    c = conn.cursor()
    c.execute("SELECT role, content FROM chat")
    data = c.fetchall()
    conn.close()
    return [{"role": r, "content": c} for r, c in data]
