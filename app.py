
import io
import re
import hmac
import streamlit as st
import requests
from pydub import AudioSegment

st.set_page_config(page_title="AI Voice Studio", page_icon="🎙️", layout="centered")

def get_secret(name, default=""):
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default

# Password gate: the app URL is not private by itself; this gate protects the interface.
APP_PASSWORD = get_secret("APP_PASSWORD")
API_KEY = get_secret("ELEVENLABS_API_KEY")
if not APP_PASSWORD or not API_KEY:
    st.error("Chưa cấu hình mật khẩu website và ElevenLabs API key. Chủ sở hữu cần thêm chúng trong phần Secrets của hosting.")
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🎙️ AI Voice Studio")
    st.caption("Không gian tạo giọng đọc truyện cá nhân")
    with st.form("login"):
        password = st.text_input("Mật khẩu riêng", type="password")
        submitted = st.form_submit_button("Đăng nhập", type="primary", use_container_width=True)
    if submitted:
        if hmac.compare_digest(password, APP_PASSWORD):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Mật khẩu chưa đúng.")
    st.stop()

API = "https://api.elevenlabs.io/v1"
if "voice_id" not in st.session_state:
    st.session_state.voice_id = get_secret("VOICE_ID")
if "voice_name" not in st.session_state:
    st.session_state.voice_name = "Giọng đọc truyện"

with st.sidebar:
    st.title("⚙️ Cài đặt")
    st.caption("Tài khoản API được lưu ở máy chủ, không hiển thị trong giao diện.")
    if st.button("Đăng xuất", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

st.title("🎙️ AI Voice Studio")
st.caption("Clone giọng mẫu · Đọc truyện dài · Xuất MP3")

st.subheader("1. Tạo giọng clone")
st.write("Tải lên mẫu giọng mà bạn có quyền sử dụng. Nên chọn bản ghi sạch, một người nói, ít nhạc nền.")
voice_name = st.text_input("Tên giọng", value=st.session_state.voice_name)
sample = st.file_uploader("File giọng mẫu", type=["wav", "mp3", "m4a"])

if sample:
    st.audio(sample.getvalue())
    try:
        audio = AudioSegment.from_file(io.BytesIO(sample.getvalue()))
        seconds = len(audio) / 1000
        st.caption(f"Thời lượng mẫu: {seconds/60:.1f} phút")
    except Exception:
        st.caption("Không đọc được thời lượng file; bạn vẫn có thể thử tải lên.")

if st.button("✨ Tạo giọng clone", type="primary", disabled=sample is None):
    try:
        headers = {"xi-api-key": API_KEY}
        files = {"files": (sample.name, sample.getvalue(), sample.type or "audio/wav")}
        with st.spinner("Đang tạo giọng clone..."):
            response = requests.post(
                f"{API}/voices/add",
                headers=headers,
                data={"name": voice_name.strip() or "Giong doc truyen"},
                files=files,
                timeout=300
            )
        if response.ok:
            payload = response.json()
            st.session_state.voice_id = payload.get("voice_id", "")
            st.session_state.voice_name = voice_name.strip() or "Giong doc truyen"
            st.success("Đã tạo giọng clone.")
            st.code(st.session_state.voice_id)
            st.info("Hãy lưu Voice ID ở nơi an toàn. Nếu cần, nhập lại Voice ID sau khi mở phiên mới.")
        else:
            st.error(f"ElevenLabs trả về lỗi {response.status_code}: {response.text[:1000]}")
    except Exception as exc:
        st.error(f"Không thể tạo giọng: {exc}")

st.divider()
st.subheader("2. Chuyển truyện thành giọng nói")
voice_id = st.text_input("Voice ID", value=st.session_state.voice_id, placeholder="Dán Voice ID của bạn")
st.session_state.voice_id = voice_id.strip()

story = st.text_area("Nội dung truyện", height=260, placeholder="Dán nội dung truyện tại đây...")
c1, c2 = st.columns(2)
with c1:
    model = st.selectbox("Model", ["eleven_multilingual_v2", "eleven_flash_v2_5"])
    stability = st.slider("Độ ổn định", 0.0, 1.0, 0.50, 0.05)
with c2:
    speed = st.slider("Tốc độ đọc", 0.7, 1.2, 1.0, 0.05)
    similarity = st.slider("Độ tương đồng", 0.0, 1.0, 0.80, 0.05)
style = st.slider("Độ biểu cảm", 0.0, 1.0, 0.20, 0.05)

def split_text(text, limit=4500):
    remaining = text.strip()
    parts = []
    while len(remaining) > limit:
        cut = max(remaining.rfind("\n", 0, limit),
                  remaining.rfind(". ", 0, limit),
                  remaining.rfind("! ", 0, limit),
                  remaining.rfind("? ", 0, limit))
        if cut < limit * 0.55:
            cut = remaining.rfind(" ", 0, limit)
        if cut < 1:
            cut = limit
        else:
            cut += 1
        parts.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    if remaining:
        parts.append(remaining)
    return parts

if st.button("🔊 Tạo giọng đọc MP3", type="primary",
             disabled=not (voice_id.strip() and story.strip())):
    chunks = split_text(story)
    headers = {"xi-api-key": API_KEY, "Content-Type": "application/json"}
    audio_parts = []
    progress = st.progress(0)
    status = st.empty()
    try:
        for idx, chunk in enumerate(chunks, start=1):
            status.write(f"Đang tạo đoạn {idx}/{len(chunks)}…")
            body = {
                "text": chunk,
                "model_id": model,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity,
                    "style": style,
                    "use_speaker_boost": True,
                    "speed": speed
                }
            }
            result = requests.post(
                f"{API}/text-to-speech/{voice_id.strip()}?output_format=mp3_44100_128",
                headers=headers, json=body, timeout=300
            )
            if not result.ok:
                raise RuntimeError(f"Đoạn {idx}: HTTP {result.status_code} – {result.text[:900]}")
            audio_parts.append(AudioSegment.from_file(io.BytesIO(result.content), format="mp3"))
            progress.progress(idx / len(chunks))
        combined = sum(audio_parts, AudioSegment.empty())
        output = io.BytesIO()
        combined.export(output, format="mp3", bitrate="192k")
        data = output.getvalue()
        status.empty()
        st.success(f"Đã tạo xong {len(chunks)} đoạn và ghép thành một file.")
        st.audio(data, format="audio/mp3")
        st.download_button("⬇️ Tải MP3", data=data, file_name="truyen_giong_clone.mp3",
                           mime="audio/mpeg", use_container_width=True)
    except Exception as exc:
        status.empty()
        st.error(str(exc))

st.divider()
st.caption("Chất lượng clone không thể bảo đảm giống hệt 100%. Việc tạo giọng và đọc văn bản sử dụng dịch vụ ElevenLabs, có thể phát sinh phí theo gói/API.")
