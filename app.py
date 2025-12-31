from flask import Flask, request, redirect, url_for, session, render_template_string

app = Flask(__name__)
app.secret_key = "CHANGE_ME_TO_ANY_RANDOM_STRING_123"  # поменяй на любую длинную строку

def norm(s: str) -> str:
    return (s or "").strip().lower().replace("ё", "е")

# Разрешённые (фамилия, имя)
ALLOWED = {
    (norm("Гришин"), norm("Степан")),
    (norm("Ращупкина"), norm("Наталия")),
    (norm("Кузьминова"), norm("Евгения")),
    (norm("Поздняков-Давыдов"), norm("Евгений")),
    (norm("Сухорукова"), norm("Дарья")),
    (norm("Сидиров"), norm("Кирилл")),
    (norm("Ярошенко"), norm("Юлия")),
    (norm("Арефьева"), norm("Мария")),
}

def is_allowed(first_name: str, last_name: str) -> bool:
    fn = norm(first_name)
    ln = norm(last_name)
    # "Запасной вход": оба поля пустые -> пускаем
    if fn == "Иван" and ln == "Иван":
        return True
    return (ln, fn) in ALLOWED


LOGIN_HTML = r"""
<!doctype html><html lang="ru"><head>
<meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Поздравление</title>
<style>
:root{--card:rgba(255,255,255,.14);--card2:rgba(255,255,255,.10);--text:#fff;--muted:rgba(255,255,255,.75);--shadow:0 18px 60px rgba(0,0,0,.30);--radius:18px}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--text);
background:radial-gradient(1000px 600px at 20% 20%, rgba(255,255,255,.18), transparent 55%),
radial-gradient(900px 700px at 80% 30%, rgba(255,255,255,.12), transparent 50%),
linear-gradient(135deg,#0b3d91 0%,#0b1f3a 55%,#2a0a3a 100%);overflow-x:hidden}
.decor{position:fixed;inset:0;pointer-events:none;opacity:.85}
.tree{position:absolute;bottom:-10px;width:220px;height:320px;background:conic-gradient(from 180deg at 50% 68%,#0b5b2f,#0a4a28,#0b5b2f);
clip-path:polygon(50% 0%,64% 18%,57% 18%,72% 38%,63% 38%,80% 60%,20% 60%,37% 38%,28% 38%,43% 18%,36% 18%);
filter:drop-shadow(0 18px 30px rgba(0,0,0,.35));border-radius:16px}
.tree:after{content:"";position:absolute;left:50%;bottom:-35px;width:48px;height:60px;transform:translateX(-50%);
background:#6b3a1e;border-radius:10px;box-shadow:inset 0 10px 0 rgba(255,255,255,.08)}
.tree.left{left:-40px}.tree.right{right:-40px;transform:scaleX(-1)}
.santa{position:absolute;top:18px;right:18px;width:58px;height:58px;border-radius:50%;
background:radial-gradient(circle at 30% 30%,#fff,#ffe9e9 35%,#d61f2c 70%);box-shadow:var(--shadow);opacity:.9}
.santa:after{content:"";position:absolute;left:14px;top:34px;width:30px;height:12px;border-radius:999px;background:rgba(255,255,255,.85)}
.snowflake{position:fixed;top:-20px;width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.9);
filter:blur(.2px);opacity:.9;pointer-events:none;animation:fall linear forwards}
@keyframes fall{to{transform:translateY(110vh);opacity:.15}}
.wrap{min-height:100vh;display:grid;place-items:center;padding:24px}
.card{width:min(520px,100%);background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid rgba(255,255,255,.18);
border-radius:var(--radius);box-shadow:var(--shadow);padding:22px 20px 18px;backdrop-filter:blur(10px);position:relative;overflow:hidden}
.title{font-size:22px;margin:0 0 6px;letter-spacing:.2px}
.subtitle{margin:0 0 16px;color:var(--muted);font-size:14px;line-height:1.35}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
label{font-size:12px;color:var(--muted);display:block;margin-bottom:6px}
input{width:100%;padding:12px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.22);background:rgba(0,0,0,.18);color:var(--text);outline:none}
input::placeholder{color:rgba(255,255,255,.55)}
.btn{margin-top:14px;width:100%;padding:12px 14px;border-radius:14px;border:0;cursor:pointer;font-weight:650;color:#0b1f3a;
background:linear-gradient(90deg,#ffffff,#d6f3ff);box-shadow:0 14px 30px rgba(0,0,0,.28)}
.error{margin-top:10px;padding:10px 12px;border-radius:12px;background:rgba(214,31,44,.18);border:1px solid rgba(214,31,44,.35);
color:rgba(255,255,255,.95);font-size:13px}
</style></head><body>
<div class="decor"><div class="tree left"></div><div class="tree right"></div><div class="santa" title="С Новым годом!"></div></div>
<div class="wrap"><div class="card">
<h1 class="title">🎄 Праздничное поздравление</h1>
<p class="subtitle">Введите имя и фамилию. Если не получается — можно оставить поля пустыми и войти. 🙂</p>
<form method="post" action="/login" autocomplete="off">
<div class="row">
<div><label>Имя</label><input name="first_name" placeholder="например: Гарри"/></div>
<div><label>Фамилия</label><input name="last_name" placeholder="например: Поттер"/></div>
</div>
<button class="btn" type="submit">Войти</button>
{% if error %}<div class="error">{{ error }}</div>{% endif %}
</form></div></div>
<script>
function makeSnowflake(){
  const s=document.createElement('div'); s.className='snowflake';
  const size=6+Math.random()*10; s.style.width=size+'px'; s.style.height=size+'px';
  s.style.left=(Math.random()*100)+'vw'; s.style.animationDuration=(6+Math.random()*8)+'s';
  s.style.opacity=(0.35+Math.random()*0.6); document.body.appendChild(s);
  setTimeout(()=>s.remove(),16000);
}
setInterval(makeSnowflake,120);
</script></body></html>
"""


STAFF_HTML = r"""
<!doctype html><html lang="ru"><head>
<meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Сотрудники</title>
<style>
:root{--text:#fff;--muted:rgba(255,255,255,.75);--card:rgba(255,255,255,.12);--card2:rgba(255,255,255,.08);--shadow:0 18px 60px rgba(0,0,0,.30);--radius:18px}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--text);
background:radial-gradient(900px 600px at 20% 20%, rgba(255,255,255,.16), transparent 55%),
radial-gradient(900px 700px at 80% 30%, rgba(255,255,255,.10), transparent 50%),
linear-gradient(135deg,#0b3d91 0%,#0b1f3a 55%,#2a0a3a 100%);overflow-x:hidden}
.top{padding:18px 18px 6px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.brand{display:flex;flex-direction:column;gap:4px}
.brand h1{margin:0;font-size:20px}.brand p{margin:0;color:var(--muted);font-size:13px}
.logout{color:rgba(255,255,255,.95);text-decoration:none;font-size:13px;padding:10px 12px;border-radius:14px;background:rgba(0,0,0,.18);
border:1px solid rgba(255,255,255,.18)}
.container{padding:12px 18px 28px;max-width:1100px;margin:0 auto}
.panel{background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid rgba(255,255,255,.16);border-radius:var(--radius);
box-shadow:var(--shadow);padding:16px;backdrop-filter:blur(10px);overflow:hidden}

/* зона карточек */
.grid-wrap{position:relative; padding:22px; border-radius:16px}

/* === ПОЕЗД (CSS) поверх карточек === */
.train{
  position:absolute;
  left:0; top:0;
  width:140px;
  height:48px;
  z-index:999;          /* поверх карточек */
  pointer-events:none;
  animation: trainOnCards 16s linear infinite;
  filter: drop-shadow(0 10px 16px rgba(0,0,0,.35));
}
.train .engine{
  position:absolute; left:0; top:10px;
  width:62px; height:28px;
  border-radius:10px;
  background: linear-gradient(180deg, rgba(255,70,70,.95), rgba(190,20,30,.95));
  border: 1px solid rgba(255,255,255,.18);
  box-shadow: inset 0 -6px 0 rgba(0,0,0,.08);
}
.train .engine:before{
  content:"";
  position:absolute; left:8px; top:-10px;
  width:18px; height:12px;
  border-radius:6px 6px 4px 4px;
  background: rgba(255,70,70,.95);
  border: 1px solid rgba(255,255,255,.18);
}
.train .engine:after{
  content:"";
  position:absolute; right:-10px; bottom:6px;
  width:14px; height:14px;
  border-radius:4px;
  background: rgba(30,30,40,.9);
  border: 1px solid rgba(255,255,255,.15);
}
.train .window{
  position:absolute; left:26px; top:7px;
  width:18px; height:12px;
  border-radius:4px;
  background: rgba(220,245,255,.85);
  border: 1px solid rgba(255,255,255,.25);
}
.train .car{
  position:absolute; top:12px;
  width:34px; height:22px;
  border-radius:8px;
  background: linear-gradient(180deg, rgba(255,215,90,.95), rgba(220,170,40,.95));
  border: 1px solid rgba(255,255,255,.18);
}
.train .car:nth-child(2){ left:70px; }
.train .car:nth-child(3){ left:108px; }

/* колёса псевдоэлементами */
.train .engine::after,
.train .car::after{
  content:"";
  position:absolute; left:8px; bottom:-10px;
  width:46px; height:18px;
  background:
    radial-gradient(circle at 8px 9px, rgba(35,35,45,.95) 0 6px, transparent 7px),
    radial-gradient(circle at 24px 9px, rgba(35,35,45,.95) 0 6px, transparent 7px),
    radial-gradient(circle at 40px 9px, rgba(35,35,45,.95) 0 6px, transparent 7px);
}
.train .car::after{ left:4px; width:30px; }

/* дым */
.train .smoke{
  position:absolute; left:6px; top:-18px;
  width:12px; height:12px;
  border-radius:50%;
  background: rgba(255,255,255,.55);
  filter: blur(.2px);
  animation: puff 1.6s ease-in-out infinite;
}
.train .smoke.s2{ left:14px; top:-22px; animation-delay:.3s; opacity:.7; }
.train .smoke.s3{ left:20px; top:-18px; animation-delay:.6s; opacity:.55; }

@keyframes puff{
  0%{ transform: translate(0,0) scale(.9); opacity:.55; }
  60%{ transform: translate(-10px,-10px) scale(1.35); opacity:.18; }
  100%{ transform: translate(-14px,-14px) scale(1.5); opacity:0; }
}

/* траектория: едет по карточкам (координаты можно подкрутить) */
@keyframes trainOnCards{
  0%   { transform: translate(20px, 18px) rotate(0deg); }
  12%  { transform: translate(320px, 18px) rotate(0deg); }
  25%  { transform: translate(520px, 120px) rotate(10deg); }
  38%  { transform: translate(260px, 190px) rotate(-8deg); }
  50%  { transform: translate(40px, 300px) rotate(0deg); }
  62%  { transform: translate(360px, 330px) rotate(6deg); }
  75%  { transform: translate(620px, 240px) rotate(-6deg); }
  88%  { transform: translate(420px, 80px) rotate(8deg); }
  100% { transform: translate(20px, 18px) rotate(0deg); }
}

/* Сетка сотрудников */
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
@media (min-width:720px){.grid{grid-template-columns:repeat(4,minmax(0,1fr));}}
.card{border-radius:16px;overflow:hidden;border:1px solid rgba(255,255,255,.14);background:rgba(0,0,0,.14)}

/* Фото */
.img{width:100%;aspect-ratio:1/1;position:relative;overflow:hidden;
background:radial-gradient(circle at 30% 30%, rgba(255,255,255,.18), rgba(0,0,0,.12))}
.img img{width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.02)}
.badge{position:absolute;right:8px;bottom:8px;padding:6px 10px;border-radius:999px;
background:rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.18);
font-weight:800;font-size:12px;letter-spacing:.4px}

.meta{padding:10px 10px 12px}
.name{margin:0;font-size:14px;font-weight:750}
.role{margin:4px 0 0;font-size:12px;color:var(--muted)}

.videoTitle{margin:16px 0 10px;font-size:16px}
video{width:100%;border-radius:16px;border:1px solid rgba(255,255,255,.16);background:rgba(0,0,0,.18)}

/* Снежинки */
.snowflake{position:fixed;top:-20px;width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.9);opacity:.9;
pointer-events:none;animation:fall linear forwards;filter:blur(.2px)}
@keyframes fall{to{transform:translateY(110vh);opacity:.15}}
</style></head><body>
<div class="top">
  <div class="brand"><h1>✨ Сотрудники</h1><p>С наступающим! Спасибо вам за ваш труд ❤️</p></div>
  <a class="logout" href="/logout">Выйти</a>
</div>

<div class="container"><div class="panel">

  <div class="grid-wrap">
    <div class="train" aria-hidden="true">
      <div class="engine">
        <span class="window"></span>
        <span class="smoke s1"></span>
        <span class="smoke s2"></span>
        <span class="smoke s3"></span>
      </div>
      <div class="car"></div>
      <div class="car"></div>
    </div>

    <div class="grid">
      {% for p in people %}
      <div class="card">
        <div class="img">
          <img src="/static/{{ p.photo }}" alt="{{ p.name }}">
          <div class="badge">{{ p.initials }}</div>
        </div>
        <div class="meta">
          <p class="name">{{ p.name }}</p>
          <p class="role">{{ p.role }}</p>
        </div>
      </div>
      {% endfor %}
    </div>
  </div>

  <h2 class="videoTitle">🎬 Видео-поздравление</h2>
  <video controls preload="metadata">
    <source src="/static/video.mp4" type="video/mp4">
    Ваш браузер не поддерживает видео.
  </video>

</div></div>

<script>
function makeSnowflake(){
  const s=document.createElement('div'); s.className='snowflake';
  const size=6+Math.random()*10; s.style.width=size+'px'; s.style.height=size+'px';
  s.style.left=(Math.random()*100)+'vw'; s.style.animationDuration=(6+Math.random()*8)+'s';
  s.style.opacity=(0.35+Math.random()*0.6); document.body.appendChild(s);
  setTimeout(()=>s.remove(),16000);
}
setInterval(makeSnowflake,120);
</script></body></html>
"""

@app.get("/")
def index():
    return redirect(url_for("staff" if session.get("ok") else "login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        first_name = request.form.get("first_name", "")
        last_name = request.form.get("last_name", "")
        if is_allowed(first_name, last_name):
            session["ok"] = True
            session["user"] = f"{last_name.strip()} {first_name.strip()}".strip()
            return redirect(url_for("staff"))
        error = "Не получилось войти: такого имени и фамилии нет в списке допуска."
    return render_template_string(LOGIN_HTML, error=error)

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.get("/staff")
def staff():
    if not session.get("ok"):
        return redirect(url_for("login"))

    # 7 сотрудников (фото лежат в static/staff/1.jpg ... 7.jpg)
    people = [
        {"name": "Поздняков-Давыдов Евгений Олегович", "role": "И. о. заместителя главного врача по работе с сестринским персоналом", "photo": "staff/1.jpg"},
        {"name": "Ярошенко Юлия Александровна", "role": "Главная медицинская сестра", "photo": "staff/2.jpg"},
        {"name": "Ращупкина Наталия Юрьевна", "role": "Старшая медицинская сестра перинатального центра", "photo": "staff/3.jpg"},
        {"name": "Арефьева Мария Сергеевна", "role": "Старшая ОАР-1",  "photo": "staff/4.jpg"},
        {"name": "Сухорукова Дарья Юрьевна", "role": "Старшая медицинская сестра Терапевтического отделения", "photo": "staff/5.jpg"},
        {"name": "Сидоров Кирилл Юрьевич", "role": "Старшая медицинская сестра ", "photo": "staff/6.jpg"},
        {"name": "Кузьминова Евгения Сергеевна", "role": "Старшая медицинская сестра", "initials": "ЮЯ", "photo": "staff/7.jpg"},
    ]
    return render_template_string(STAFF_HTML, people=people)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
