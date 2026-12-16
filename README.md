# kaiwa-tts

Kịch bản hội thoại tiếng Nhật → MP3 nhiều giọng, chạy tự động bằng GitHub Actions.

## Cách dùng
1. Khai báo nhân vật và giọng trong `characters.yml`.
2. Thêm kịch bản vào `scripts/tên.txt`, mỗi dòng dạng `ユイ：câu thoại`.
   Dòng bắt đầu bằng `#` là ghi chú, bị bỏ qua.
3. `git push`. Action tự chạy và tạo `output/tên.mp3`
   (tải ở tab **Actions → Artifacts**, hoặc lấy ngay trong thư mục `output/`).
   Có thể chạy tay: **Actions → Generate kaiwa audio → Run workflow**.

## Chạy trên máy
```
pip install -r requirements.txt   # cần ffmpeg
python generate.py                # tất cả scripts/*.txt
python generate.py scripts/morning.txt
```
