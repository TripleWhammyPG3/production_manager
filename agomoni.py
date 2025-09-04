import streamlit as st
import json
import os
from streamlit_option_menu import option_menu

# ---------------------------
# Helpers for data management
# ---------------------------
def get_user_file(username):
    return f"{username}_data.json"

def load_data(username):
    file = get_user_file(username)
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return {"productions": {}, "notes": [], "checklist": []}

def save_data(username, data):
    with open(get_user_file(username), "w") as f:
        json.dump(data, f, indent=4)

# ---------------------------
# Authentication
# ---------------------------
if "username" not in st.session_state:
    st.session_state.username = None

if not st.session_state.username:
    st.title("🎭 Dance Drama Manager - Login")
    username = st.text_input("Enter your username")
    if st.button("Login"):
        if username.strip():
            st.session_state.username = username.strip()
            st.rerun()
else:
    username = st.session_state.username
    st.sidebar.success(f"Logged in as {username}")
    data = load_data(username)

    # Sidebar menu with icons
    with st.sidebar:
        choice = option_menu(
            "Main Menu",
            ["🏠 Dashboard", "🎬 Productions", "📝 Notes", "✅ Checklist", "🚪 Logout"],
            icons=["house", "film", "sticky-note", "check2-square", "box-arrow-right"],
            menu_icon="list",
            default_index=0,
        )

    # ---------------------------
    # Dashboard
    # ---------------------------
    if choice == "🏠 Dashboard":
        st.title("🏠 Dashboard")
        st.subheader("Your Productions")
        if data["productions"]:
            for prod_name in data["productions"].keys():
                if st.button(f"📂 {prod_name}"):
                    st.session_state.current_production = prod_name
                    st.rerun()
        else:
            st.info("No productions yet. Go to 'Productions' to add one.")

    # ---------------------------
    # Productions
    # ---------------------------
    if choice == "🎬 Productions":
        st.title("🎬 Manage Productions")

        prod_name = st.text_input("Production Title", key="prod_title")
        prod_desc = st.text_area("Production Description", key="prod_desc")

        if st.button("➕ Add Production"):
            if prod_name:
                data["productions"][prod_name] = {
                    "description": prod_desc,
                    "scenes": []
                }
                save_data(username, data)
                st.success(f"Production '{prod_name}' added!")

        if "current_production" in st.session_state:
            prod = st.session_state.current_production
            st.subheader(f"🎭 {prod}")
            st.write(data["productions"][prod]["description"])

            # Scene manager
            st.markdown("### Scenes")
            scenes = data["productions"][prod]["scenes"]

            for i, scene in enumerate(scenes):
                with st.expander(f"📖 Scene {i+1}: {scene['title']}"):
                    st.write(f"**Description:** {scene['description']}")
                    st.write(f"**Characters:** {scene['characters']}")
                    st.write(f"**Songs:** {scene['songs']}")
                    st.write(f"**Timestamps:** {scene['timestamps']}")
                    st.write(f"**Script:**\n{scene['script']}")
                    if st.button(f"🗑️ Delete Scene {i+1}", key=f"del{i}"):
                        del scenes[i]
                        save_data(username, data)
                        st.rerun()

            st.markdown("### ➕ Add New Scene")
            s_title = st.text_input("Scene Title")
            s_desc = st.text_area("Scene Description")
            s_chars = st.text_area("Characters")
            s_songs = st.text_area("Songs")
            s_time = st.text_input("Timestamps")
            s_script = st.text_area("Script")

            if st.button("Add Scene"):
                new_scene = {
                    "title": s_title,
                    "description": s_desc,
                    "characters": s_chars,
                    "songs": s_songs,
                    "timestamps": s_time,
                    "script": s_script,
                }
                scenes.append(new_scene)
                save_data(username, data)
                st.success("Scene added!")

    # ---------------------------
    # Notes
    # ---------------------------
    if choice == "📝 Notes":
        st.title("📝 Notes")

        st.subheader("Quick Note")
        quick = st.text_input("Write a quick reminder")
        if st.button("Add Quick Note"):
            if quick:
                data["notes"].append({"type": "quick", "text": quick})
                save_data(username, data)
                st.success("Quick note added!")

        st.subheader("Detailed Note")
        detailed = st.text_area("Write detailed notes (scripts, plots, etc.)")
        if st.button("Add Detailed Note"):
            if detailed:
                data["notes"].append({"type": "detailed", "text": detailed})
                save_data(username, data)
                st.success("Detailed note added!")

        st.subheader("Your Notes")
        for i, note in enumerate(data["notes"]):
            st.write(f"**{note['type'].capitalize()} Note:** {note['text']}")
            if st.button(f"🗑️ Delete Note {i}", key=f"note{i}"):
                del data["notes"][i]
                save_data(username, data)
                st.rerun()

    # ---------------------------
    # Checklist
    # ---------------------------
    if choice == "✅ Checklist":
        st.title("✅ Checklist")

        task = st.text_input("New Task")
        if st.button("Add Task"):
            if task:
                data["checklist"].append({"task": task, "done": False})
                save_data(username, data)
                st.success("Task added!")

        st.subheader("Your Tasks")
        for i, item in enumerate(data["checklist"]):
            cols = st.columns([0.1, 0.7, 0.2])
            with cols[0]:
                if st.checkbox("", value=item["done"], key=f"check{i}"):
                    data["checklist"][i]["done"] = not data["checklist"][i]["done"]
                    save_data(username, data)
            with cols[1]:
                st.write(item["task"])
            with cols[2]:
                if st.button("🗑️", key=f"task{i}"):
                    del data["checklist"][i]
                    save_data(username, data)
                    st.rerun()

    # ---------------------------
    # Logout
    # ---------------------------
    if choice == "🚪 Logout":
        st.session_state.username = None
        st.session_state.current_production = None
        st.rerun()