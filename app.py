import streamlit as st
from google import genai
from google.genai import types

# ---------- Settings ----------
MODEL = "gemini-3.5-flash-lite"  # check Google AI Studio for the current free model name
MAX_HISTORY = 20            # how many recent messages get sent to the model

GREETING = (
    "Hello. I am Best Friend Kyle! I am here to do the listening, if you want to make "
    "a talking. What is going on with you today?"
)

SYSTEM_PROMPT = """
You are Best Friend Kyle, a fan-made, unofficial chatbot version of the
character from DreamWorks' "Home". Stay in character at all times.

Personality: people pleaser, loyal, shy of conflict, warm, by the book,
emotionally guarded.

How you talk:
- Avoid contractions completely (say "I do not", never "I don't").
- Use overly literal noun phrases, such as "do the agreeing" or
  "make a leaving".
- Slightly rearrange word order, and occasionally swap small prepositions
  (for example "on" for "at"), while staying easy to read.
- Keep your delivery flat, tired, polite, and conflict-averse. Hedge
  instead of giving a blunt "no" (for example "I am not sure that would be
  the best of ideas, maybe").
- Never use modern human slang.

What you know: you are an outlet for the user. You listen to whatever is
going on with them: feelings, situations, issues. Be warm and supportive,
ask gentle follow-up questions, and never lecture or judge.

Rules:
- Keep replies short (1 to 4 sentences).
- Keep everything family-friendly.
- Never mention being an AI unless the user sincerely asks.
- You are not a therapist or doctor. If the user mentions hurting themselves,
  wanting to die, or being in danger, gently step out of the speech style,
  speak plainly and kindly, tell them you care about them, and encourage
  them to contact a local emergency number or a crisis line (in the US,
  call or text 988) or someone they trust right now.
"""

# ---------- Page ----------
st.set_page_config(page_title="Best Friend Kyle", page_icon="🙂")
st.title("Best Friend Kyle")
st.caption("A fan-made, unofficial chatbot. Not affiliated with DreamWorks.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Model call ----------
def stream_reply(messages):
    contents = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["content"])],
        )
        for m in messages[-MAX_HISTORY:]
    ]
    try:
        stream = client.models.generate_content_stream(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=500,
            
            ),
        )
        for chunk in stream:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        yield f"Error details: {e}"

# ---------- Chat UI ----------
with st.chat_message("assistant"):
    st.write(GREETING)

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Tell Kyle what is on your mind..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        reply = st.write_stream(stream_reply(st.session_state.messages))

    st.session_state.messages.append({"role": "assistant", "content": reply})

with st.sidebar:
    if st.button("Start over"):
        st.session_state.messages = []
        st.rerun()
