---
name: clip-3d
description: Dựng clip hoạt hình 3D bằng three.js (nhân vật biết diễn, máy quay điện ảnh, xuất MP4). Dùng khi người dùng muốn làm clip 3D, hoạt hình 3D, nhân vật 3D, hoặc phần hình 3D cho một clip có giọng đọc.
---

# Dựng clip 3D

Mẫu chạy được: `bo-nong-dap-xe/3d/` (`scene.js` là cảnh, `render.js` xuất phim) và `bo-nong-dap-xe/audio.py` (nhạc, tiếng động). Đọc mẫu trước, chép khung kỹ thuật, nhưng nghĩ nhân vật, bối cảnh, màu và góc máy mới cho mỗi clip.

## Thứ tự làm
1. Viết câu chuyện một đoạn ngắn: ai, muốn gì, chuyện bất ngờ gì, kết ra sao. Có giọng đọc thì lấy mốc giây của từng câu làm mốc cảnh.
2. Chụp khoảng 12 khung rải đều, ghép lưới, xem, sửa.
3. Xuất mẫu 10–15 giây, gửi người dùng duyệt. Chưa duyệt thì chưa làm cả clip.
4. Làm cả clip, xem lưới lại (dày hơn ở đoạn hành động nhanh), xuất bản cuối, kiểm tra độ dài và âm lượng.

## Hình
- Cả clip một phong cách. Một thế giới liền mạch có tiền cảnh, trung cảnh, hậu cảnh; tránh đặt vật trước bức tường trống.
- Nhân vật luôn làm một việc có mục đích, có lấy đà, va chạm, phản ứng nét mặt. Không lấy lắc lư hay khói bay làm chuyển động chính.
- Mỗi cảnh một góc máy có lý do: giới thiệu, cận chi tiết, cận mặt, toàn cảnh hành động, kết. Đổi cảnh bằng cắt dứt khoát, không mờ chồng.
- Ánh sáng: một nguồn chính có bóng đổ, một nguồn viền ngược sáng, ánh sáng nền nhẹ. Màu trời, sương và biển cùng một bảng màu.
- Có chữ thì chừa chỗ ngay từ khi đặt máy quay. Chữ không đè chữ, không che mặt nhân vật.

## Kỹ thuật
- `draw(t)` tính mọi thứ từ thời gian `t`, không cộng dồn, để xuất song song nhiều khung.
- Mặt lưới tự dựng: kiểm tra chiều tam giác. Thân xám hoặc rỗng là bị lộn mặt.
- Màu trong shader tự viết phải đổi sang tuyến tính (`pow(c, 2.2)`) trước `colorspace_fragment`, không thì nhạt.
- Bánh xe, vật xoay: góc quay mỗi khung phải nhỏ hơn nửa khoảng cách giữa hai nan.
- Tham số thời gian của ffmpeg viết `0.4`, không viết `.4`.

## Lệnh
Chạy trong thư mục `3d/`; đặt `OUT` là thư mục tạm.
- Cài: `npm install`. Máy cloud có sẵn Playwright, Chromium, ffmpeg, Python và numpy; máy khác phải tự có.
- Xem thử vài khung: `OUT=<tạm> node render.js 1 4 6.5`
- Ghép lưới: `ffmpeg -y -pattern_type glob -i '<tạm>/still-*.jpg' -vf scale=640:-1,tile=4x3 -frames:v 1 <tạm>/luoi.jpg` (Git Bash trên Windows có thể không hỗ trợ `glob`)
- Xuất phim: `OUT=<tạm> node render.js`
- Khổ dọc TikTok: đổi `1920, 1080` và `16 / 9` trong `scene.js`, đổi cỡ canvas trong `index.html`, rồi đặt lại góc máy cho khung dọc.

## Giao hàng
- Nói thật phần chưa kiểm được, nhất là âm thanh chưa nghe bằng tai.
- Không đưa tài liệu nội bộ ngân hàng hay dữ liệu khách hàng vào repo.
- Commit mã nguồn và push ngay khi có bản duyệt được, vì máy cloud bị thu hồi.
