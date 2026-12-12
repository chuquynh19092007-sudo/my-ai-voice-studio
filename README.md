
# AI Voice Studio – website cá nhân

Website Streamlit để tạo voice clone và chuyển truyện dài thành MP3 bằng ElevenLabs API.

## Triển khai để dùng riêng

Cần:
- Tài khoản GitHub
- Tài khoản Streamlit Community Cloud
- Tài khoản ElevenLabs có quyền dùng Voice Cloning và TTS

### 1) Đưa mã nguồn lên GitHub
1. Tải và giải nén ZIP.
2. Tạo một repository GitHub mới.
3. Tải lên `app.py`, `requirements.txt`, `packages.txt`, `.gitignore`, `README.md`.
4. Không tải API key hoặc mật khẩu lên GitHub.

### 2) Deploy
1. Mở https://share.streamlit.io/ và đăng nhập bằng GitHub.
2. Chọn **Create app**.
3. Chọn repository, branch `main`, file chính `app.py`.
4. Deploy.

### 3) Cài thông tin bí mật
Trong trang quản lý app trên Streamlit, mở **App settings → Secrets** và thêm:

```toml
APP_PASSWORD = "dat-mot-mat-khau-dai-va-rieng"
ELEVENLABS_API_KEY = "dan-api-key-cua-ban"
```

Lưu lại; app sẽ khởi động lại. Mỗi lần mở link sẽ cần mật khẩu.

### 4) Sử dụng
1. Mở URL app bằng Safari.
2. Đăng nhập bằng `APP_PASSWORD`.
3. Tải file WAV/MP3/M4A giọng mẫu.
4. Nhấn **Tạo giọng clone** và lưu Voice ID.
5. Dán truyện, chỉnh thiết lập, nhấn **Tạo giọng đọc MP3**.
6. Nghe thử và tải MP3.

## Quan trọng về quyền riêng tư và chi phí
- Đường link Streamlit không tự động riêng tư. Ứng dụng có màn hình mật khẩu ở cấp giao diện; ai có URL vẫn có thể nhìn thấy màn hình đăng nhập. Dùng mật khẩu mạnh và không chia sẻ URL.
- Repository GitHub có thể để private nếu gói/thiết lập triển khai của Streamlit hỗ trợ; kiểm tra quyền truy cập hiện hành trước khi chọn. Dù repo private, hãy giữ API key trong Secrets, không đưa vào mã nguồn.
- Audio mẫu và văn bản được gửi tới ElevenLabs để xử lý. Không đưa nội dung nhạy cảm lên dịch vụ.
- API có thể phát sinh phí. Kiểm tra hạn mức và giá của tài khoản ElevenLabs.
- Không thể cam kết clone giống hệt 100%.
- Chỉ clone giọng khi có quyền và sự đồng ý hợp lệ.

## Chạy thử trên máy tính
Cài Python và FFmpeg, sau đó:
```bash
pip install -r requirements.txt
streamlit run app.py
```
