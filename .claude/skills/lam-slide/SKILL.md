---
name: lam-slide
description: Làm slide, bài trình chiếu đẹp theo đúng nguyên tắc người dùng đã dặn, mặc định là một file HTML nhiều hiệu ứng, có nút chọn slide và nút Chỉnh sửa. Dùng khi người dùng nhắn "làm slide", "trình chiếu", "thuyết trình", "powerpoint", "pptx", "html trình chiếu", hoặc gửi tài liệu nhờ làm bài trình bày.
---

# Làm slide

Gom từ mọi góp ý của người dùng về slide, 11–12/2026. Slide và clip là hai việc riêng: không lấy quy tắc, khung hay công cụ của clip sang slide.

## 1. Luật quan trọng nhất: hình lấy từ nội dung
Đọc hết tài liệu người dùng gửi rồi mới chọn hình, màu, biểu tượng, hiệu ứng. Trước khi dựng, điền đủ 5 mục:

| Mục | Câu hỏi |
|---|---|
| Nội dung | Tài liệu này thật ra nói về gì? |
| Hình chính | Đồ vật cụ thể nào của chủ đề dẫn dắt cả bộ? |
| Màu | Bảng màu nào hợp chủ đề đó? |
| Biểu tượng | Một bộ biểu tượng duy nhất, hợp giọng chủ đề |
| Hiệu ứng | Đồ vật đó ngoài đời chuyển động ra sao? |

Mẫu cách nghĩ, không dùng lại y nguyên:
- Thẻ: chiếc thẻ 3D lật, số trên thẻ nhảy. Người dùng khen kiểu này.
- Thanh toán: máy in hoá đơn, giấy cuộn, chữ gõ dần.
- Xe: xe chạy vào, đèn nháy, số liệu là kim đồng hồ quét.
- Hội nghị vùng biển: mặt trời lặn, thuyền ghé từng đảo, số liệu là mực nước dâng.

## 2. Cấm
- Khung nền xanh có vòng tròn quay, sóng vòng. Bị chê nhiều lần.
- Ánh sáng lướt từ trái sang: vệt quét nền, ánh lướt qua chữ, ánh lướt trên đường kẻ.
- Dùng lại hình chính, màu nền hay kiểu chuyển động của bộ trước. Xem `da-dung.md` cạnh file này trước khi chọn; làm xong thêm một dòng.
- Chữ chạm hoặc đè lên hình minh hoạ, chữ đè chữ.
- Hình hoạt hình cho chủ đề ngân hàng, công việc. Kiểu cũ thập niên 90.
- Nhạc nền trong slide.
- Chép nguyên mẫu của người khác. Chỉ học cách làm.
- Bịa số liệu, thêm ý không có trong nguồn. Không tìm được nguồn thì bỏ và nói rõ.
- Canva, trừ khi người dùng yêu cầu.

## 3. Chữ và bố cục
- Chữ to, lấp khung cân đối, không để mảng trống lớn. Mức tối thiểu trên khung 1920×1080: tiêu đề 54–68px, chữ trong thẻ 38px, ghi chú 36px, số nổi bật 130–260px, tiêu đề bìa lên tới 250px.
- Chữ dài thì rút câu hoặc tách slide, không thu nhỏ chữ.
- Canh đều, không rớt một chữ xuống dòng cuối, không tách từ ghép ("Việt Nam", "đăng cai"): nối bằng dấu cách không ngắt `\u00a0`.
- Đúng chính tả, đúng dấu câu và nhãn người dùng viết. Phông phải đủ dấu tiếng Việt.
- Đủ mọi mục trong tài liệu gốc.
- Dòng đầu mỗi slide nói rõ ý chính, người nghe hiểu ngay.

## 4. Hiệu ứng
- Nhiều và đa dạng, nhưng mỗi hiệu ứng có lý do. Hiệu ứng nhấn chỉ chạy một lần.
- Con số quan trọng phải nổi bật khi hiện ra.
- Bìa và trang mở chương độc đáo. Bìa, cảm ơn, kết luận: tinh tế, sang trọng, không phô trương.
- Tôn trọng chế độ giảm chuyển động của máy.
- Mỗi slide một chuyển động chính lấy từ nội dung, các chuyển động khác chỉ phụ họa. Mờ dần rồi trồi lên không tính là ý tưởng.
- Nhịp: phản hồi khi bấm 0,1–0,15 giây; đổi trạng thái nhỏ 0,15–0,3; đổi bố cục 0,3–0,5; khoảnh khắc chính 0,5–0,8. Rời đi nhanh hơn đi vào. Vào nhanh rồi hãm êm: `cubic-bezier(0.16, 1, 0.3, 1)`, không chạy đều đều; chỉ nảy khi vật ngoài đời có nảy.
- Đổi trạng thái thì giữ vật cũ biến thành vật mới (thẻ phóng to thành trang, số cũ lăn thành số mới), không xóa hết rồi hiện lại.
- Nhấn một ý: làm mờ các ý còn lại, ý đang nói sáng và to hơn.

## 5. Thương hiệu
- Có logo thì dùng file gốc, đặt phía trên, chừa vùng trống quanh logo. Không vẽ lại, không lấy logo đơn vị khác.
- Mặc định màu thương hiệu làm điểm nhấn, màu nền theo nội dung. Khi người dùng yêu cầu "nhận diện chuẩn" hoặc slide nói về sản phẩm của chính đơn vị (26/12/2026): nền trắng, các mảng lớn chỉ dùng đúng màu thương hiệu.
- Logo kèm tên chi nhánh ở góc trên trái mọi trang, cùng một chỗ, luôn trên nền trắng; mảng màu và hình không được lấn vào vùng quanh logo.
- Vẽ màn hình ứng dụng thì ghi rõ là hình minh hoạ, dùng dữ liệu giả.
- Kho này công khai: không lưu logo, số liệu, tài liệu ngân hàng, thông tin khách hàng vào đây. Bộ slide cần những thứ đó thì nhắc người dùng làm trên máy tính.

## 6. Bản HTML phải có
- Một file `.html` duy nhất, mở được khi không có mạng: nhúng sẵn phông, hình, thư viện.
- Khung 1920×1080 tự co theo màn hình.
- Qua slide bằng phím mũi tên, bấm chuột, vuốt. **Một lần bấm hoặc vuốt chỉ đi một bước**, chặn lướt đúp.
- Nút **chọn nhanh slide**.
- Nút tên đúng là **Chỉnh sửa**: bấm vào chữ là sửa, lưu lại được ra file. Trong lúc sửa, nút tới/lui đi từng bước hiệu ứng, không nhảy thẳng sang slide sau; hiện "Slide 13/20 · bước 2/4".
- Tắt gạch đỏ kiểm tra chính tả (`spellcheck="false"`), tránh vạch đỏ dưới hoặc ngang chữ.
- Bố cục có thể sửa theo kiểu storyboard khi người dùng cần.

Người dùng đòi PowerPoint thì xuất `.pptx` sửa được. Không nói gì thì làm HTML.

## 7. Thứ tự làm
1. Người dùng chỉ cần đưa chủ đề hoặc tài liệu. Tự thiết kế trọn bộ, không bắt điền mẫu.
2. Đọc nguồn, tra số liệu nếu cần, ghi nguồn.
3. Điền bảng 5 mục, đối chiếu `da-dung.md`.
4. Bộ trên 10 slide: gửi bìa và 2 slide nội dung cho xem trước. Bộ ngắn: làm trọn.
5. Tìm 2–3 thiết kế thật cùng chủ đề để tham khảo cách sắp chữ, khoảng cách, màu; ghi học gì ở mẫu nào, không chép. Dựng, rồi chụp từng slide ở nhiều thời điểm và **tự nhìn ảnh**: chữ nhỏ, chữ chạm hình, rớt chữ, mảng trống, sai chính tả.
6. Dùng skill `impeccable:impeccable` soát chữ, khoảng cách, chuyển động; sửa rồi chụp lại. Bấm thử hết bộ: tới, lui, vuốt, chọn nhanh, Chỉnh sửa rồi lưu và mở lại.
7. Sửa xong mới gửi. Nói rõ phần nào đã kiểm, phần nào chưa.
8. Góp ý mới của người dùng: ghi vào file này ngay trong phiên, commit và push.

## 8. Công cụ trên cloud
Có sẵn:

| Cần gì | Dùng |
|---|---|
| Ý tưởng hình, chữ, màu cho HTML | skill `frontend-design:frontend-design` |
| Thêm chuyển động, soát và đánh bóng | skill `impeccable:impeccable` |
| Biểu đồ, thẻ số liệu | skill `dataviz` |
| Nhận xét bố cục độc lập | skill `design:design-critique` |
| File PowerPoint | skill `anthropic-skills:pptx` |
| Slide có link mở ngay, tải được PPTX/PDF | mẫu Slides của Claude (artifact); ít hiệu ứng hơn HTML tự dựng |
| Chụp và bấm thử | Playwright, Chromium |

Lấy miễn phí qua npm khi dựng, rồi nhúng vào file: `gsap` (chuyển động), `lucide-static` (biểu tượng), `@fontsource/be-vietnam-pro` (phông tiếng Việt).

Quy tắc cài thêm: chỉ đồ miễn phí, đọc nội dung và kiểm nguồn trước. Thứ gì tốn tiền hoặc cần tạo tài khoản phải hỏi người dùng. Không dùng dịch vụ gửi nội dung slide ra ngoài.

Khung chạy được: `slide/hrv/` (`src.html` là slide, `dong.js` nhúng phông và thư viện thành một file, `chup.js` chụp theo mốc giây, `thu.js` bấm thử). Chạy `npm install` rồi `node dong.js`. Chép phần điều khiển (bước, vuốt, chọn slide, Chỉnh sửa, lưu); hình, màu, hiệu ứng phải làm mới. Khung hiện chỉ có một slide, bộ nhiều slide phải mở rộng phần chuyển slide. Hình SVG phủ toàn khung phải đặt `pointer-events:none`, không thì che nút bấm.

Khung cũ và kho mẫu (`frontend-slides`, 67 phong cách, nền động, infographic) nằm trong skill `lam-slide` trên máy tính người dùng, chưa có ở đây. Muốn dùng thì người dùng gửi thư mục đó sau khi bỏ dữ liệu nội bộ.

Bộ thiết kế người dùng gửi clip giới thiệu (26/12/2026): Impeccable đã có và dùng ở bước 6. Emil Kowalski (`emilkowalski/skills`, chuyển động mượt) và Taste (`Leonxlnx/taste-skill`, bắt tham khảo thiết kế thật) chưa cài, chưa đọc được mã nguồn từ cloud; ý chính đã đưa vào mục 4 và bước 5.
