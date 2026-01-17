import streamlit as st
import requests

API_BASE="https://notes-app-ggdw.onrender.com"

st.set_page_config(page_title="Notes App", layout="centered")

st.title("Notes App using Streamlit and FastAPI")
st.write("Backend : FastAPI Notes API")

# ✅ Initialize session_state safely (IMPORTANT)
if "t" not in st.session_state:
    st.session_state["t"] = ""
if "c" not in st.session_state:
    st.session_state["c"] = ""

# Update fields session
if "update_mode" not in st.session_state:
    st.session_state["update_mode"] = False
if "update_id" not in st.session_state:
    st.session_state["update_id"] = None
if "update_title" not in st.session_state:
    st.session_state["update_title"] = ""
if "update_content" not in st.session_state:
    st.session_state["update_content"] = ""


def reset_fields():
    # ✅ safe reset
    st.session_state["t"] = ""
    st.session_state["c"] = ""


st.subheader("➕ Add Note")

title = st.text_input("Title", key="t")
content = st.text_area("Content", key="c")  # ✅ better than text_input for content

col1, col2 = st.columns(2)

with col1:
    if st.button("Add Note ✅"):
        if st.session_state["t"].strip() == "" or st.session_state["c"].strip() == "":
            st.error("Title and Content can't be empty")
        else:
            try:
                res = requests.post(
                    f"{API_BASE}/notes",
                    json={"title": st.session_state["t"], "content": st.session_state["c"]},
                    timeout=10
                )
                if res.status_code == 200:
                    st.success("Note Added ✅")
                    reset_fields()
                    st.rerun()
                else:
                    st.error(res.text)
            except Exception as e:
                st.error(f"Backend error: {e}")

with col2:
    st.button("Reset ❌", on_click=reset_fields)

st.divider()

# ===========================
# ✅ Fetch & Show notes
# ===========================

st.subheader("📌 ALL NOTES")

try:
    res = requests.get(f"{API_BASE}/notes", timeout=10)

    if res.status_code == 200:
        notes = res.json().get("notes", [])

        if len(notes) == 0:
            st.info("No notes found")
        else:
            for note in notes:
                with st.expander(f"{note['id']} - {note['title']}"):
                    st.write(note["content"])
                    st.caption(f"Created : {note.get('created_at', 'N/A')}")

                    b1, b2 = st.columns(2)

                    # ✅ Delete
                    with b1:
                        if st.button(f"Delete Note {note['id']}", key=f"del_{note['id']}"):
                            del_res = requests.delete(
                                f"{API_BASE}/notes/{note['id']}",
                                timeout=10
                            )
                            if del_res.status_code == 200:
                                st.success("Deleted ✅")
                                st.rerun()
                            else:
                                st.error(del_res.text)

                    # ✅ Update
                    with b2:
                        if st.button(f"Update Note {note['id']}", key=f"upd_{note['id']}"):
                            st.session_state["update_mode"] = True
                            st.session_state["update_id"] = note["id"]
                            st.session_state["update_title"] = note["title"]
                            st.session_state["update_content"] = note["content"]
                            st.rerun()

    else:
        st.error("Backend Not running / wrong response")

except Exception as e:
    st.error(f"Backend Not running: {e}")


# ===========================
# ✅ Update section
# ===========================

if st.session_state["update_mode"] and st.session_state["update_id"] is not None:
    st.divider()
    st.subheader(f"✏ Update Note ID: {st.session_state['update_id']}")

    new_title = st.text_input(
        "New Title",
        value=st.session_state["update_title"],
        key="new_title_input"
    )

    new_content = st.text_area(
        "New Content",
        value=st.session_state["update_content"],
        key="new_content_input"
    )

    col_save, col_cancel = st.columns(2)

    with col_save:
        if st.button("✅ Save Update"):
            if new_title.strip() == "" or new_content.strip() == "":
                st.error("Title and Content can't be empty")
            else:
                try:
                    upd_res = requests.put(
                        f"{API_BASE}/notes/{st.session_state['update_id']}",
                        json={"title": new_title, "content": new_content},
                        timeout=10
                    )

                    if upd_res.status_code == 200:
                        st.success("✅ Updated Successfully")

                        # ✅ Reset update mode
                        st.session_state["update_mode"] = False
                        st.session_state["update_id"] = None
                        st.session_state["update_title"] = ""
                        st.session_state["update_content"] = ""

                        st.rerun()
                    else:
                        st.error(upd_res.text)

                except Exception as e:
                    st.error(f"Update failed: {e}")

    with col_cancel:
        if st.button("❌ Cancel Update"):
            st.session_state["update_mode"] = False
            st.session_state["update_id"] = None
            st.session_state["update_title"] = ""
            st.session_state["update_content"] = ""
            st.rerun()