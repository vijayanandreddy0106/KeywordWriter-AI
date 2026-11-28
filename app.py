import os
import psycopg2
from psycopg2.extras import DictCursor
import secrets
import smtplib
from email.message import EmailMessage
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from google import genai
from google.genai import types
from ddgs import DDGS

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB total request limit
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or os.urandom(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["JSON_SORT_KEYS"] = False
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

class DatabaseCursor:
    """Small SQLite-compatible cursor adapter for the existing application."""
    def __init__(self, cursor, lastrowid=None):
        self._cursor = cursor
        self.lastrowid = lastrowid

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()


class DatabaseConnection:
    """PostgreSQL connection with qmark placeholders for minimal app changes."""
    def __init__(self):
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL is missing. Add your Supabase PostgreSQL connection string to the environment.")
        self._conn = psycopg2.connect(DATABASE_URL, cursor_factory=DictCursor, connect_timeout=15, sslmode="require")

    def execute(self, query, params=()):
        sql = query.replace("?", "%s")
        is_insert = sql.lstrip().upper().startswith("INSERT INTO")
        if is_insert and " RETURNING " not in sql.upper():
            sql = sql.rstrip().rstrip(";") + " RETURNING id"
        cur = self._conn.cursor()
        cur.execute(sql, params)
        lastrowid = None
        if is_insert:
            inserted = cur.fetchone()
            if inserted is not None:
                lastrowid = inserted[0]
        return DatabaseCursor(cur, lastrowid)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type is None:
                self._conn.commit()
            else:
                self._conn.rollback()
        finally:
            self._conn.close()
        return False


def db():
    return DatabaseConnection()

def init_db():
    # Tables are managed in the Supabase SQL Editor; fail early if connection is missing.
    with db() as conn:
        conn.execute("SELECT 1")

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify(error="Please log in to continue."), 401
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

_gemini_client = None
def get_client():
    global _gemini_client
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise ValueError("Gemini API key missing. Add it to your .env file.")
    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=key)
    return _gemini_client

def generate_research_content(keyword, audience, tone, length):
    client = get_client()
    prompt = f"""
You are an expert SEO strategist and factual content writer.
Create a useful, accurate, detailed content pack for this topic.
Primary keyword: {keyword}
Target audience: {audience or "general readers"}
Writing tone: {tone}
Desired length: {length}
Accuracy rules:
- Use your existing knowledge. Do not claim that you performed a live web search.
- Do not invent statistics, dates, studies, quotations, URLs, or named sources.
- Flag details that may have changed and should be verified from a current source.
- Explain concepts clearly and give practical examples.
- Avoid keyword stuffing and repetitive filler.
Return exactly these sections:
## QUICK SUMMARY
Explain the topic clearly in 3-5 sentences.
## KEYWORD IDEAS
Give 15 relevant related and long-tail keyword phrases, one per line.
## SEO TITLE IDEAS
Give 5 natural, compelling, accurate title ideas, one per line.
## META DESCRIPTION
Write one engaging search-result description, around 140-160 characters.
## DETAILED CONTENT
Write the requested length as a complete, well-structured article with introduction, headings, examples and conclusion.
## IMPORTANT POINTS
List 5 useful takeaways. Flag anything time-sensitive.
## CONTENT OPTIMIZATION
Give 5 specific suggestions for the intended audience.
"""
    response = client.models.generate_content(
        model=MODEL_NAME, contents=prompt,
        config=types.GenerateContentConfig(temperature=0.4, max_output_tokens=8192))
    result = (response.text or "").strip()
    if not result:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return result, []

@app.get("/")
def home():
    return render_template("home.html")

@app.get("/about")
def about():
    return render_template("about.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as conn:
            user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password. Please try again.", "error")
    return render_template("auth.html", mode="login")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(name) < 2 or len(name) > 60:
            flash("Please enter a name between 2 and 60 characters.", "error")
        elif "@" not in email or len(email) > 160:
            flash("Please enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        else:
            try:
                with db() as conn:
                    cur = conn.execute(
                        "INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)",
                        (name, email, generate_password_hash(password), datetime.now().strftime("%Y-%m-%d %H:%M")))
                    session.clear()
                    session["user_id"] = cur.lastrowid
                    session["user_name"] = name
                return redirect(url_for("dashboard"))
            except psycopg2.IntegrityError:
                flash("An account with this email already exists. Please log in.", "error")
    return render_template("auth.html", mode="signup")

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        with db() as conn:
            user = conn.execute("SELECT id,email FROM users WHERE email=?", (email,)).fetchone()
        # Always show the same response to avoid revealing registered email addresses.
        if user:
            mail_host = os.getenv("MAIL_SERVER", "smtp.gmail.com")
            mail_port = int(os.getenv("MAIL_PORT", "587"))
            mail_user = os.getenv("MAIL_USERNAME", "")
            mail_pass = os.getenv("MAIL_PASSWORD", "")
            if not mail_user or not mail_pass:
                flash("Password reset email is not configured yet. Ask the site administrator to configure Gmail SMTP.", "error")
                return render_template("forgot_password.html")
            serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])
            token = serializer.dumps(user["email"], salt="keywordwriter-password-reset")
            reset_url = url_for("reset_password", token=token, _external=True)
            message = EmailMessage()
            message["Subject"] = "Reset your KeywordWriter AI password"
            message["From"] = mail_user
            message["To"] = user["email"]
            message.set_content(f"We received a request to reset your KeywordWriter AI password. Open this link within 30 minutes:\n\n{reset_url}\n\nIf you did not request this, ignore this email.")
            try:
                with smtplib.SMTP(mail_host, mail_port, timeout=20) as server:
                    server.starttls()
                    server.login(mail_user, mail_pass)
                    server.send_message(message)
            except Exception:
                app.logger.exception("Password reset email could not be sent")
                flash("We could not send the reset email. Please check the email service settings and try again.", "error")
                return render_template("forgot_password.html")
        flash("If that email belongs to an account, a password reset link has been sent.", "success")
        return redirect(url_for("login"))
    return render_template("forgot_password.html")

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])
    try:
        email = serializer.loads(token, salt="keywordwriter-password-reset", max_age=1800)
    except SignatureExpired:
        flash("This reset link has expired. Please request a new one.", "error")
        return redirect(url_for("forgot_password"))
    except BadSignature:
        flash("This reset link is invalid. Please request a new one.", "error")
        return redirect(url_for("forgot_password"))
    if request.method == "POST":
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            with db() as conn:
                conn.execute("UPDATE users SET password_hash=? WHERE email=?", (generate_password_hash(password), email))
            flash("Password updated. You can now log in.", "success")
            return redirect(url_for("login"))
    return render_template("reset_password.html")

@app.post("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.get("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user_name=session.get("user_name", "Creator"))

@app.post("/api/generate")
@login_required
def api_generate():
    data = request.get_json(silent=True) or {}
    keyword = (data.get("keyword") or "").strip()
    if len(keyword) < 2:
        return jsonify(error="Please enter a keyword with at least 2 characters."), 400
    if len(keyword) > 180:
        return jsonify(error="Please keep the keyword under 180 characters."), 400
    audience = (data.get("audience") or "general readers").strip()[:120]
    tone = (data.get("tone") or "Professional").strip()[:40]
    length = (data.get("length") or "Medium (600–900 words)").strip()[:50]
    try:
        content, sources = generate_research_content(keyword, audience, tone, length)
        with db() as conn:
            cur = conn.execute(
                "INSERT INTO generations(keyword,created_at,content,user_id) VALUES(?,?,?,?)",
                (keyword, datetime.now().strftime("%Y-%m-%d %H:%M"), content, session["user_id"]))
        return jsonify(id=cur.lastrowid, keyword=keyword, content=content, sources=sources)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception as exc:
        message = str(exc)
        if "429" in message or "RESOURCE_EXHAUSTED" in message:
            message = "Gemini free-tier request limit reached. Wait for the quota to reset or check Google AI Studio usage."
        elif "403" in message or "PERMISSION_DENIED" in message:
            message = "Gemini API access denied. Check your API key and model access."
        elif "404" in message or "NOT_FOUND" in message:
            message = f"Model '{MODEL_NAME}' is not available for this API key. Check GEMINI_MODEL in .env."
        return jsonify(error=message), 502

@app.get("/anand-ai")
@login_required
def anand_ai():
    return render_template("anand_ai.html", user_name=session.get("user_name", "Creator"))

def _web_search(query):
    """Return a small set of public web results for the current question."""
    try:
        results = DDGS().text(query, max_results=5)
        cleaned = []
        for item in results or []:
            title = (item.get("title") or "").strip()
            url = (item.get("href") or "").strip()
            snippet = (item.get("body") or "").strip()
            if url.startswith(("https://", "http://")):
                cleaned.append(f"Title: {title}\nURL: {url}\nSummary: {snippet}")
        return "\n\n".join(cleaned)
    except Exception:
        app.logger.exception("Anand AI web search failed")
        return ""


def _anand_generate(message, history, use_web=False, attachments=None):
    web_context = ""
    if use_web:
        search_results = _web_search(message)
        if search_results:
            web_context = (
                "LIVE WEB SEARCH RESULTS (use relevant results, be transparent, "
                "and include source URLs as markdown links):\n"
                + search_results + "\n\n"
            )
        else:
            web_context = (
                "The user requested web search, but the search service returned "
                "no results. Be transparent; do not pretend that you searched.\n\n"
            )
    prompt = web_context + """You are Anand AI, a helpful general-purpose assistant. Answer the user's actual question clearly and accurately. Support programming, education, maths, writing, and everyday topics. Adapt to the user's language, including Telugu or English. For coding, provide runnable code and explain important steps. Do not claim to browse the live internet or know current facts unless a tool actually provides them. If unsure, say so.

"""
    for role, content in history[-12:]:
        prompt += f"{role.upper()}: {content[:4000]}\n"
    prompt += f"USER: {message}\nASSISTANT:"
    contents = [prompt]
    for attachment in attachments or []:
        contents.append(types.Part.from_bytes(
            data=attachment["data"], mime_type=attachment["mime_type"]
        ))
    response = get_client().models.generate_content(
        model=MODEL_NAME, contents=contents,
        config=types.GenerateContentConfig(temperature=0.5, max_output_tokens=4096))
    answer = (response.text or "").strip()
    if not answer:
        raise RuntimeError("The AI returned an empty response. Please try again.")
    return answer

def _anand_error(exc):
    message = str(exc)
    if "429" in message or "RESOURCE_EXHAUSTED" in message:
        return "Gemini request limit reached. Please wait and try again."
    if "403" in message or "PERMISSION_DENIED" in message:
        return "Gemini access denied. Please check your API key and model access."
    if "404" in message or "NOT_FOUND" in message:
        return f"Model '{MODEL_NAME}' is unavailable. Check GEMINI_MODEL in .env."
    app.logger.exception("Anand AI request failed")
    return "Anand AI could not respond right now. Please try again."

@app.get("/api/anand/conversations")
@login_required
def anand_conversations():
    with db() as conn:
        rows = conn.execute("SELECT id,title,updated_at FROM anand_conversations WHERE user_id=? ORDER BY updated_at DESC,id DESC LIMIT 50", (session["user_id"],)).fetchall()
    return jsonify(items=[dict(r) for r in rows])

@app.get("/api/anand/conversations/<int:conversation_id>")
@login_required
def anand_conversation_messages(conversation_id):
    with db() as conn:
        owner = conn.execute("SELECT id FROM anand_conversations WHERE id=? AND user_id=?", (conversation_id,session["user_id"])).fetchone()
        if not owner:
            return jsonify(error="Chat not found."),404
        rows = conn.execute("SELECT role,content,created_at FROM anand_messages WHERE conversation_id=? AND user_id=? ORDER BY id", (conversation_id,session["user_id"])).fetchall()
    return jsonify(items=[dict(r) for r in rows])

@app.delete("/api/anand/conversations/<int:conversation_id>")
@login_required
def anand_delete_conversation(conversation_id):
    with db() as conn:
        conn.execute("DELETE FROM anand_messages WHERE conversation_id=? AND user_id=?", (conversation_id,session["user_id"]))
        conn.execute("DELETE FROM anand_conversations WHERE id=? AND user_id=?", (conversation_id,session["user_id"]))
    return jsonify(ok=True)

@app.post("/api/anand-chat")
@login_required
def api_anand_chat():
    # Multipart form allows a message plus PDF/image attachments.
    message = (request.form.get("message") or "").strip()
    conversation_id = request.form.get("conversation_id") or None
    if conversation_id is not None:
        try:
            conversation_id = int(conversation_id)
        except (TypeError, ValueError):
            return jsonify(error="Invalid conversation ID. Start a new chat."), 400
    use_web = request.form.get("use_web", "false").lower() == "true"
    files = request.files.getlist("files")
    allowed_mimes = {"application/pdf", "image/png", "image/jpeg", "image/webp", "image/gif"}
    attachments = []
    for uploaded in files:
        if not uploaded or not uploaded.filename:
            continue
        mime_type = (uploaded.mimetype or "").lower()
        if mime_type not in allowed_mimes:
            return jsonify(error=f"Unsupported file type: {uploaded.filename}. Upload PDF, PNG, JPG, WEBP or GIF."), 400
        raw = uploaded.read()
        if not raw:
            return jsonify(error=f"{uploaded.filename} is empty."), 400
        if len(raw) > 15 * 1024 * 1024:
            return jsonify(error=f"{uploaded.filename} is larger than 15 MB."), 400
        attachments.append({"name": uploaded.filename, "mime_type": mime_type, "data": raw})
    if not message and not attachments:
        return jsonify(error="Type a message or attach a file first."), 400
    if len(message) > 8000:
        return jsonify(error="Please keep your message under 8,000 characters."), 400
    if not message:
        message = "Please analyze the attached file and explain its contents."
    if attachments:
        names = ", ".join(a["name"] for a in attachments)
        saved_message = f"{message}\n[Attached: {names}]"
    else:
        saved_message = message
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        if conversation_id:
            conv = conn.execute("SELECT id FROM anand_conversations WHERE id=? AND user_id=?", (conversation_id,session["user_id"])).fetchone()
            if not conv:
                return jsonify(error="Chat not found. Start a new chat."),404
        else:
            title = (message[:42] + ("…" if len(message)>42 else "")) or (attachments[0]["name"] if attachments else "File chat")
            cur = conn.execute("INSERT INTO anand_conversations(user_id,title,created_at,updated_at) VALUES(?,?,?,?)", (session["user_id"],title,now,now))
            conversation_id = cur.lastrowid
        prior_rows = conn.execute("SELECT role,content FROM anand_messages WHERE conversation_id=? AND user_id=? ORDER BY id DESC LIMIT 12", (conversation_id,session["user_id"])).fetchall()
        history = [(r["role"],r["content"]) for r in reversed(prior_rows)]
        conn.execute("INSERT INTO anand_messages(conversation_id,user_id,role,content,created_at) VALUES(?,?,?,?,?)", (conversation_id,session["user_id"],"user",saved_message,now))
    try:
        answer = _anand_generate(message,history,use_web=use_web,attachments=attachments)
        with db() as conn:
            conn.execute("INSERT INTO anand_messages(conversation_id,user_id,role,content,created_at) VALUES(?,?,?,?,?)", (conversation_id,session["user_id"],"model",answer,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.execute("UPDATE anand_conversations SET updated_at=? WHERE id=? AND user_id=?", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),conversation_id,session["user_id"]))
        return jsonify(answer=answer,conversation_id=conversation_id)
    except ValueError as exc:
        return jsonify(error=str(exc)),400
    except Exception as exc:
        return jsonify(error=_anand_error(exc)),502

@app.post("/api/anand-regenerate")
@login_required
def anand_regenerate():
    data = request.get_json(silent=True) or {}
    conversation_id = data.get("conversation_id")
    if not conversation_id:
        return jsonify(error="No active chat to regenerate."),400
    with db() as conn:
        conv = conn.execute("SELECT id FROM anand_conversations WHERE id=? AND user_id=?", (conversation_id,session["user_id"])).fetchone()
        if not conv:
            return jsonify(error="Chat not found."),404
        rows = conn.execute("SELECT id,role,content FROM anand_messages WHERE conversation_id=? AND user_id=? ORDER BY id", (conversation_id,session["user_id"])).fetchall()
        if not rows or rows[-1]["role"] != "model":
            return jsonify(error="There is no answer to regenerate yet."),400
        last_answer_id = rows[-1]["id"]
        last_user_index = next((i for i in range(len(rows)-2,-1,-1) if rows[i]["role"]=="user"),None)
        if last_user_index is None:
            return jsonify(error="No question found to regenerate."),400
        user_message = rows[last_user_index]["content"]
        history = [(r["role"],r["content"]) for r in rows[:last_user_index]]
    try:
        answer = _anand_generate(user_message,history)
        with db() as conn:
            conn.execute("UPDATE anand_messages SET content=?,created_at=? WHERE id=? AND user_id=?", (answer,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),last_answer_id,session["user_id"]))
            conn.execute("UPDATE anand_conversations SET updated_at=? WHERE id=? AND user_id=?", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),conversation_id,session["user_id"]))
        return jsonify(answer=answer)
    except Exception as exc:
        return jsonify(error=_anand_error(exc)),502

@app.get("/api/history")
@login_required
def api_history():
    with db() as conn:
        rows = conn.execute(
            "SELECT id,keyword,created_at FROM generations WHERE user_id=? ORDER BY id DESC LIMIT 10",
            (session["user_id"],)).fetchall()
    return jsonify(items=[dict(row) for row in rows])

@app.get("/api/history/<int:item_id>")
@login_required
def api_history_item(item_id):
    with db() as conn:
        row = conn.execute("SELECT * FROM generations WHERE id=? AND user_id=?",
                           (item_id, session["user_id"])).fetchone()
    if not row:
        return jsonify(error="History item not found."), 404
    return jsonify(id=row["id"], keyword=row["keyword"], content=row["content"])

@app.delete("/api/history/<int:item_id>")
@login_required
def api_delete(item_id):
    with db() as conn:
        conn.execute("DELETE FROM generations WHERE id=? AND user_id=?", (item_id, session["user_id"]))
    return jsonify(ok=True)

@app.get("/api/stats")
@login_required
def api_stats():
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM generations WHERE user_id=?", (session["user_id"],)).fetchone()[0]
        unique = conn.execute("SELECT COUNT(DISTINCT keyword) FROM generations WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    return jsonify(total=total, unique=unique)

init_db()
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
