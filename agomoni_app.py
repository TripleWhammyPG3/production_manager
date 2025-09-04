import streamlit as st
import json
import os

# --- Helper functions ---
def get_filename(user):
    return f"{user}_data.json"

def load_data(user):
    filename = get_filename(user)
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return json.load(f)
    return {"scenes": [], "checklist": []}

def save_data(user, data):
    filename = get_filename(user)
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

# --- Login system ---
if "user" not in st.session_state:
    st.title("🎭 Program Planner")
    username = st.text_input("Enter your username to continue:")
    if st.button("Login") and username.strip():
        st.session_state.user = username.strip()
        st.rerun()
    st.stop()

user = st.session_state.user
st.sidebar.success(f"Logged in as: {user}")

# Load/save user-specific data
data = load_data(user)

# --- Scene Manager ---
st.header("🎬 Scene Manager")

for i, scene in enumerate(data["scenes"]):
    with st.expander(f"Scene {i+1}: {scene['title']}"):
        st.write("**Description:**", scene["description"])
        st.write("**Characters:**", ", ".join(scene["characters"]))
        st.write("**Songs:**", ", ".join(scene["songs"]))
        st.write("**Script:**", scene["script"])
        if st.button("Delete Scene", key=f"delete_{i}"):
            data["scenes"].pop(i)
            save_data(user, data)
            st.rerun()

with st.expander("➕ Add New Scene"):
    title = st.text_input("Scene Title")
    desc = st.text_area("Description")
    chars = st.text_input("Characters (comma separated)")
    songs = st.text_input("Songs (comma separated)")
    script = st.text_area("Script")
    if st.button("Save Scene"):
        data["scenes"].append({
            "title": title,
            "description": desc,
            "characters": chars.split(",") if chars else [],
            "songs": songs.split(",") if songs else [],
            "script": script
        })
        save_data(user, data)
        st.success("✅ Scene Saved!")
        st.rerun()

# --- Checklist ---
st.header("☑️ Checklist")
for i, item in enumerate(data["checklist"]):
    col1, col2 = st.columns([4, 1])
    with col1:
        done = st.checkbox(item["task"], value=item["done"], key=f"chk_{i}")
        data["checklist"][i]["done"] = done
    with col2:
        if st.button("❌", key=f"delchk_{i}"):
            data["checklist"].pop(i)
            save_data(user, data)
            st.rerun()
save_data(user, data)

new_task = st.text_input("New Task")
if st.button("Add Task"):
    if new_task.strip():
        data["checklist"].append({"task": new_task.strip(), "done": False})
        save_data(user, data)
        st.success("✅ Task added!")
        st.rerun()
