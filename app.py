import streamlit as st
import json
import os
import random
from datetime import datetime

# --- הגדרות עיצוב ---
st.set_page_config(page_title="הבית המנצנץ שלי", page_icon="✨", layout="wide")

def local_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;700&display=swap');
        html, body, [class*="css"] { font-family: 'Assistant', sans-serif; text-align: right; direction: rtl; }
        .main { background-color: #fff9f5; }
        .stMetric { background-color: white; padding: 15px; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
        .task-card { background-color: white; padding: 20px; border-radius: 15px; border-right: 5px solid #ffb7b2; margin-bottom: 10px; box-shadow: 2px 2px 10px rgba(0,0,0,0.03); }
        .stButton>button { border-radius: 25px; transition: all 0.3s; }
        .stButton>button:hover { transform: scale(1.05); background-color: #ffb7b2; color: white; }
        </style>
        """, unsafe_allow_html=True)

local_css()

# --- ניהול נתונים ---
DB_FILE = "home_data.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"inventory": {}, "tasks": []}

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

if 'db' not in st.session_state:
    st.session_state.db = load_data()

db = st.session_state.db

# --- לוגיקה של דאשבורד ---
total_tasks = len(db["tasks"])
done_tasks = sum(1 for t in db["tasks"] if t["done"])
open_tasks = total_tasks - done_tasks
progress = (done_tasks / total_tasks) if total_tasks > 0 else 0

# --- תפריט צדדי (Sidebar) ---
with st.sidebar:
    st.title("תפריט ✨")
    menu = st.radio("לאן נלך?", ["🏠 דאשבורד", "📝 המשימות שלי", "🎲 משימת הפתעה", "📦 ניהול הבית", "⚙️ גיבוי"])
    st.divider()
    st.write("קהילת הבית המנצנץ 💖")

# --- 🏠 דאשבורד ---
if menu == "🏠 דאשבורד":
    st.title("הבית המנצנץ שלך ✨")
    st.write(f"היום יום {datetime.now().strftime('%A')}, איזה יום נפלא להרגיש בבית!")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("משימות שסיימת", f"{done_tasks} ✅")
    col2.metric("משימות שמחכות לך", f"{open_tasks} ⏳")
    col3.metric("מדד הנצנוץ", f"{int(progress*100)}%")
    
    st.progress(progress)
    
    if progress == 1 and total_tasks > 0:
        st.balloons()
        st.success("את פשוט מלכה! הכל מוכן ומנצנץ. לכי לנוח!")
    
    st.divider()
    
    # תצוגת חדרים בדאשבורד
    st.write("### סטטוס לפי חדרים")
    rooms = list(db["inventory"].keys())
    if not rooms:
        st.info("עדיין לא הגדרת חדרים ב'ניהול הבית'. בואי נתחיל משם!")
    else:
        cols = st.columns(len(rooms) if len(rooms) < 4 else 4)
        for idx, room in enumerate(rooms):
            room_tasks = [t for t in db["tasks"] if t["room"] == room]
            room_open = sum(1 for t in room_tasks if not t["done"])
            with cols[idx % 4]:
                st.markdown(f"**{room}**")
                if room_open == 0:
                    st.write("✨ מושלם")
                else:
                    st.write(f"⏳ {room_open} משימות")

# --- 📝 המשימות שלי ---
elif menu == "📝 המשימות שלי":
    st.title("רשימת המשימות 📝")
    
    # הוספת משימה חדשה בעיצוב נקי
    with st.expander("➕ להוסיף משימה חדשה"):
        c1, c2, c3 = st.columns([2,1,1])
        task_text = c1.text_input("מה צריך לעשות?")
        room_options = list(db["inventory"].keys())
        selected_room = c2.selectbox("באיזה חדר?", room_options) if room_options else None
        item_options = db["inventory"].get(selected_room, []) if selected_room else []
        selected_item = c3.selectbox("חפץ/אזור", ["כללי"] + item_options)
        
        if st.button("הוספי באהבה"):
            if task_text and selected_room:
                db["tasks"].append({
                    "id": random.randint(1000, 9999),
                    "room": selected_room,
                    "item": selected_item,
                    "task": task_text,
                    "done": False
                })
                save_data(db)
                st.rerun()

    st.divider()
    
    # הצגת משימות פתוחות
    open_list = [t for t in db["tasks"] if not t["done"]]
    if not open_list:
        st.write("### אין משימות פתוחות. איזה רוגע! ☕")
    else:
        for t in open_list:
            st.markdown(f"""
                <div class="task-card">
                    <strong>{t['task']}</strong><br>
                    <small>📍 {t['room']} | 📦 {t['item']}</small>
                </div>
            """, unsafe_allow_html=True)
            c1, c2, _ = st.columns([1,1,4])
            if c1.button("סיימתי! ✅", key=f"done_{t['id']}"):
                t["done"] = True
                save_data(db)
                st.toast("אלופה! זה נרשם", icon="🌸")
                st.rerun()
            if c2.button("מחיקה 🗑️", key=f"del_{t['id']}"):
                db["tasks"].remove(t)
                save_data(db)
                st.rerun()

# --- 🎲 משימת הפתעה ---
elif menu == "🎲 משימת הפתעה":
    st.title("משימת הפתעה 🎲")
    st.write("מרגישה שקצת קשה להחליט? תני לי לבחור בשבילך משהו קטן לעשות.")
    
    open_list = [t for t in db["tasks"] if not t["done"]]
    
    if not open_list:
        st.success("אין משימות! לכי לעשות משהו שאת אוהבת ❤️")
    else:
        if st.button("בחרי לי משימה ברנדומליות! ✨"):
            chosen = random.choice(open_list)
            st.session_state.surprise = chosen
            
        if 'surprise' in st.session_state:
            s = st.session_state.surprise
            st.markdown(f"""
                <div style="background-color: #ffb7b2; padding: 30px; border-radius: 20px; text-align: center; color: white;">
                    <h2 style="color: white;">המשימה שלך היא:</h2>
                    <h1 style="color: white;">{s['task']}</h1>
                    <p>ב{s['room']} (קשור ל{s['item']})</p>
                </div>
            """, unsafe_allow_html=True)
            if st.button("עשיתי, אפשר משימה אחרת?"):
                for t in db["tasks"]:
                    if t['id'] == s['id']:
                        t['done'] = True
                        save_data(db)
                        del st.session_state.surprise
                        st.balloons()
                        st.rerun()

# --- 📦 ניהול הבית (Inventory) ---
elif menu == "📦 ניהול הבית":
    st.title("ניהול הבית והמלאי 🏠")
    st.write("כאן את מגדירה מה יש בכל חדר כדי שהמשימות יהיו מדויקות.")
    
    col_a, col_b = st.columns(2)
    room_name = col_a.text_input("שם החדר (למשל: סלון)")
    item_name = col_b.text_input("מה יש שם? (למשל: ספה)")
    
    if st.button("הוספי לבית"):
        if room_name and item_name:
            if room_name not in db["inventory"]:
                db["inventory"][room_name] = []
            if item_name not in db["inventory"][room_name]:
                db["inventory"][room_name].append(item_name)
                save_data(db)
                st.rerun()

    st.divider()
    for room, items in db["inventory"].items():
        with st.expander(f"📍 {room}"):
            st.write(", ".join(items))
            if st.button(f"מחיקת חדר {room}", key=f"del_room_{room}"):
                del db["inventory"][room]
                # מחיקת משימות שקשורות לחדר שנמחק
                db["tasks"] = [t for t in db["tasks"] if t["room"] != room]
                save_data(db)
                st.rerun()

# --- ⚙️ גיבוי ---
elif menu == "⚙️ גיבוי":
    st.title("הגדרות וגיבוי ⚙️")
    st.write("הנתונים נשמרים אוטומטית, אבל תמיד טוב שיהיה עותק.")
    
    json_str = json.dumps(db, ensure_ascii=False, indent=4)
    st.download_button("הורדת קובץ גיבוי (JSON)", data=json_str, file_name="my_home.json")
    
    if st.button("איפוס כל האפליקציה (זהירות!)"):
        if st.checkbox("אני מבינה שזה ימחק הכל"):
            st.session_state.db = {"inventory": {}, "tasks": []}
            save_data(st.session_state.db)
            st.rerun()
