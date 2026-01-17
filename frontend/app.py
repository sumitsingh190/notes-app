import streamlit as st
import requests

API_BASE="https://notes-app-ggdw.onrender.com"

st.set_page_config(page_title="Notes App", layout="centered")

st.title("Notes App using Streamlit and FastAPI")
st.write(("Backend : FastAPI Notes API"))

def reset_fields():
    st.session_state["t"] = ""
    st.session_state["c"] = ""

st.subheader("Add Note")

title = st.text_input("Title", key="t")
content = st.text_input("Content", key="c")

col1, col2 = st.columns(2)

with col1:
    if st.button("Add Note ✅"):
        if st.session_state["t"].strip() == "" or st.session_state["c"].strip() == "":
            st.error("Title and Content can't be empty")
        else:
            res = requests.post(
                f"{API_BASE}/notes",
                json={"title": st.session_state["t"], "content": st.session_state["c"]}
            )
            if res.status_code == 200:
                st.success("Note Added ✅")
                reset_fields()
                st.rerun()
            else:
                st.error(res.text)

with col2:
    st.button("Reset ❌", on_click=reset_fields)
    
st.divider()

st.subheader(" ALL NOTES ")

res=requests.get(f"{API_BASE}/notes")
if res.status_code==200:
    notes=res.json()["notes"]

    if len(notes)==0:
        st.info("No notes found")
    else:
        for note in notes:
            with st.expander(f"{note['id']} - {note['title']}"):
                st.write(note["content"])
                st.caption(f"Created : {note['created_at']}")

                col1,col2 = st.columns(2)

                with col1:
                    if st.button(f"Delete Note {note['id']}"):
                        del_res=requests.delete(f"{API_BASE}/notes/{note['id']}")
                        if del_res.status_code==200:
                            st.success("Deleted")
                            st.rerun()
                        else:
                            st.error(del_res.text)
                
                with col2:
                    if st.button(f" Update Note {note['id']}"):
                        st.session_state['update_id']=note['id']
                        st.session_state['update_title']=note['title']
                        st.session_state['update_content']=note['content']

else:
    st.error("Backend Not running")

if "update_id" in st.session_state:
    st.subheader(f"✏ Update Note ID: {st.session_state['update_id']}")

    new_title = st.text_input("New Title", value=st.session_state["update_title"])
    new_content = st.text_area("New Content", value=st.session_state["update_content"])

    if st.button("✅ Save Update"):
        upd_res = requests.put(
            f"{API_BASE}/notes/{st.session_state['update_id']}",
            json={"title": new_title, "content": new_content}
        )

        if upd_res.status_code == 200:
            st.success("✅ Updated Successfully")
            del st.session_state["update_id"]
            st.rerun()
        else:
            st.error(upd_res.text)