import streamlit as st
import json
import os

# --- הגדרות עיצוב ותצוגה ---
st.set_page_config(page_title="הבית המנצנץ שלי", page_icon="🏡", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #fdfdfd; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] {
        height: 50px; white-space: pre-wrap; background-color: #f0f2f6;
        border-radius: 10px 10px 0px 0px; gap: 1px; padding: 10px;
    }
    .stTabs [aria-selected="true"] { background-color: #ffb7b2 !important; color: white !important; }
    div[data-testid="stExpander"] { border: 1px solid #ffb7b2; border-radius: 15px; background-color: #fffaf0; }
    </style>
    """, unsafe_allow_html=True)

# --- פונקציות לניהול נתונים (הגיבוי שלך) ---
DB_FILE = "home_data.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"inventory": {}, "tasks": []}

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# אתחול הנתונים
if 'db' not in st.session_state:
    st.session_state.db = load_data()

db = st.session_state.db

# --- כותרת ---
st.title("הבית המנצנץ שלך ✨")
st.subheader(f"היי מהממת, איזה כיף שבאת לטפל בבית באהבה.")

# --- תפריט ראשי בטאבים ---
tab_tasks, tab_inventory, tab_settings = st.tabs(["📝 המשימות שלי", "🏠 מה יש לי בבית", "⚙️ הגדרות וגיבוי"])

# --- טאב 2: ניהול מלאי (כאן את מגדירה את הבית) ---
with tab_inventory:
    st.write("### בואי נמפה את הבית")
    col_room, col_item = st.columns(2)
    
    with col_room:
        room_name = st.text_input("שם החדר (למשל: מטבח, סלון, מקלחת)")
    with col_item:
        item_name = st.text_input("מה יש בחדר הזה? (למשל: מכונת קפה, ארון שירות, עציץ)")
    
    if st.button("הוספי לבית שלי"):
        if room_name and item_name:
            if room_name not in db["inventory"]:
                db["inventory"][room_name] = []
            if item_name not in db["inventory"][room_name]:
                db["inventory"][room_name].append(item_name)
                save_data(db)
                st.success(f"איזה יופי, הוספנו {item_name} ל{room_name}!")
                st.rerun()

    st.divider()
    st.write("#### המבנה של הבית שלך:")
    for room, items in db["inventory"].items():
        with st.expander(f"📍 {room}"):
            for itm in items:
                st.write(f"• {itm}")
            if st.button(f"מחיקת {room}", key=f"del_{room}"):
                del db["inventory"][room]
                save_data(db)
                st.rerun()

# --- טאב 1: ניהול משימות חכם ---
with tab_tasks:
    # יצירת משימה חדשה
    st.write("### מה נעשה היום?")
    
    with st.expander("➕ הוספת משימה חדשה"):
        task_text = st.text_input("מה המשימה?")
        # בחירת חדר מתוך המלאי הקיים
        room_options = list(db["inventory"].keys())
        selected_room = st.selectbox("באיזה חדר?", room_options if room_options else ["נא להוסיף חדרים קודם"])
        
        # בחירת פריט מתוך החדר שנבחר
        item_options = db["inventory"].get(selected_room, [])
        selected_item = st.selectbox("קשור לפריט ספציפי?", ["כללי"] + item_options)

        if st.button("הוספי לרשימה"):
            new_task = {
                "id": len(db["tasks"]),
                "room": selected_room,
                "item": selected_item,
                "task": task_text,
                "done": False
            }
            db["tasks"].append(new_task)
            save_data(db)
            st.balloons()
            st.rerun()

    st.divider()

    # הצגת המשימות לפי חדרים
    active_rooms = list(set([t["room"] for t in db["tasks"] if not t["done"]]))
    
    if not active_rooms:
        st.info("הכל מתוקתק! אין משימות פתוחות. זמן לקפה? ☕")
    else:
        for room in active_rooms:
            st.markdown(f"#### ✨ {room}")
            room_tasks = [t for t in db["tasks"] if t["room"] == room and not t["done"]]
            
            for t in room_tasks:
                col_check, col_txt, col_del = st.columns([0.1, 0.8, 0.1])
                if col_check.checkbox("", key=f"task_{t['id']}"):
                    t["done"] = True
                    save_data(db)
                    st.toast(f"אלופה! סיימת עם ה{t['item']}", icon="💖")
                    st.rerun()
                
                display_text = f"**{t['task']}**"
                if t['item'] != "כללי":
                    display_text += f" (ב{t['item']})"
                col_txt.write(display_text)
                
                if col_del.button("🗑️", key=f"del_t_{t['id']}"):
                    db["tasks"].remove(t)
                    save_data(db)
                    st.rerun()

    # משימות שהושלמו
    with st.expander("ראי מה כבר הספקת היום (היסטוריה)"):
        done_tasks = [t for t in db["tasks"] if t["done"]]
        for dt in done_tasks:
            st.write(f"✅ {dt['task']} (ב{dt['room']})")

# --- טאב 3: הגדרות וגיבוי ---
with tab_settings:
    st.write("### ניהול הנתונים שלך")
    st.write("הנתונים נשמרים אוטומטית בכל שינוי.")
    
    # אפשרות להוריד גיבוי ידני
    json_string = json.dumps(db, ensure_ascii=False, indent=4)
    st.download_button(
        label="הורידי קובץ גיבוי למחשב (JSON)",
        file_name="home_backup.json",
        mime="application/json",
        data=json_string
    )
    
    if st.button("מחיקת כל הנתונים והתחלה מחדש (זהירות!)"):
        if st.checkbox("אני בטוחה שזה מה שאני רוצה"):
            st.session_state.db = {"inventory": {}, "tasks": []}
            save_data(st.session_state.db)
            st.rerun()
