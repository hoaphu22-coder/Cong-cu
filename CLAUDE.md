# Làm clip cho người dùng

Người dùng không rành kỹ thuật và chỉ nhắn yêu cầu bằng lời thường, có khi một câu ngắn hoặc một link. Tự hiểu, tự làm trọn. Không bắt điền mẫu, không bắt nhớ lệnh, tên skill hay cú pháp. Trả lời tiếng Việt, ngắn, dễ hiểu.

## Trước khi làm clip
Đọc `he-thong-video.md` và làm đủ mục 3 "Bước sáng tạo bắt buộc" trước khi viết mã. Người dùng đã chê "copy là chính", "học rồi để đó": không có phiếu ý tưởng thì chưa được dựng.

## Khi nhận yêu cầu làm clip
- Dùng skill `clip-3d` nếu người dùng không nói kiểu khác.
- Phần không nói thì tự chọn: khổ dọc 9:16, 30–60 giây, có giọng Mỹ Duyên, phụ đề, nhạc. Chỉ hỏi khi thiếu thì chắc chắn làm sai, và hỏi một lần duy nhất.
- Làm một mạch: lời, giọng, hình, tự soát và Claude thứ hai soát trên ảnh chụp trước khi xuất, sửa, xuất bản nhẹ, soát lại một lượt, rồi gửi. Người dùng góp ý một lượt, sửa xong mới xuất bản 1080p. Clip trên 60 giây thì gửi mẫu 10–15 giây trước.
- Có link hoặc file clip mẫu: học theo mục "Học clip mẫu" trong skill, rồi áp dụng ngay vào clip đang làm.

## Khi nhận yêu cầu làm slide
Dùng skill `lam-slide`. Slide và clip là hai việc riêng, không lẫn quy tắc của nhau.

## Nguyên tắc chung
- Mặc định suy nghĩ kỹ, không đợi dặn. Đọc hết nguồn người dùng đưa rồi mới làm, bám sát nguồn.
- Tự làm, tự kiểm xong mới báo. Xong thì tóm tắt đổi gì, gửi file nào. Chỉ sửa phần được yêu cầu, giữ nguyên phần còn lại.
- "Học là phải áp dụng. Ko lý thuyết rồi quên." Điều gì bị nhắc lần hai thì ghi vào đây. Cần chuyện cũ thì tự tìm trong các phiên trước, không bắt người dùng kể lại.
- Tốn tiền, tốn hạn mức, đăng ký hay cài thứ có phí: hỏi thật kỹ trước, tuyệt đối không tự làm. Ưu tiên đồ miễn phí.
- Không cài, không chạy thứ có nguy cơ virus, mất dữ liệu, chiếm quyền máy.
- Hỏi trước khi xoá hay ghi đè file của người dùng. Riêng bản cũ của cùng một clip thì xoá, chỉ giữ bản cuối.
- Cấm gửi cho Codex (OpenAI) hay đưa lên web công khai: dữ liệu khách hàng, số liệu nội bộ, tài liệu ngân hàng và nội dung rút ra từ chúng. Không chắc thì không gửi.

## Người dùng đã dặn
Hình:
- Một phong cách xuyên suốt một clip, không lúc 3D lúc hình vẽ. Không chèn ảnh thật vào clip hoạt hình.
- Học cách làm, không chép ý: "Tuyệt đối ko dc copy, phải sáng tạo". Cảnh phù hợp Việt Nam.
- Mười clip liên tiếp không trùng phong cách, màu nền, hiệu ứng, màu chữ, minh họa, phụ đề, chuyển cảnh, câu kết. Xem `da-lam.md` trước khi chọn.
- Nhân vật phải diễn, cảnh phải có việc xảy ra. Bị chê nặng: "như ảnh 3D tĩnh", góc máy cứ nghiêng một bên, chuyển cảnh không mượt, một cảnh mà nhiều góc nhìn kỳ cục.
- Hình phải ăn khớp với lời đang đọc và người xem hiểu ngay vì sao có nó.
- Vật phải dễ nhận ra, màu đúng thực tế.
- Không lặp hiệu ứng ánh sáng lướt từ trái sang.
- Người dùng muốn 3D "xịn xò nhiều hiệu ứng", đã chê ý tưởng sách giấy dựng nổi. Bộ hiệu ứng dùng lại được: `xuong-khop/lab.js` (sàn phản chiếu, viền sáng, tia lửa, đường hầm sáng). Kiểu hình vẫn phải khác clip trước.
- Nhân vật có sẵn (Queenie, chị Út, anh Hùng): lấy đúng hình cũ của kênh, đồ lại từng nét rồi phồng thành 3D như `banker-thang-12/bup.js`. Không tự vẽ kiểu mới: người dùng đã chê bốn lần "xấu", "đầu to bất thường", "không giống". Gửi hình nhân vật cho người dùng duyệt trước khi dựng cả clip. Soát nhân vật cả mặt trước, hai bên và sau lưng (người dùng chê mặt sau, trái, phải xấu); trong clip ưu tiên quay mặt ra trước, mặt luôn nét, đồ cầm phải dính tay.
- Kênh "Chuyện Banker": nhân vật chính Queenie (tóc nâu cột lệch, hoa trắng, vest xanh, nơ đỏ, bảng tên), giọng Mỹ Duyên. Không nêu tên ngân hàng, lãi suất; không có cảnh khách tặng quà nhân viên; không ghi số tập. Nhắc xin duyệt truyền thông trước khi đăng.
- Mỗi clip đổi hẳn tông màu: người dùng chê "thấy giống giống nhau các clip rồi đó". Phòng giao dịch của Chuyện Banker dùng tông xanh dương đậm, trắng, điểm đỏ theo màu ngân hàng của người dùng; chỉ dùng màu, không đưa tên hay logo lên hình.
- Kênh sách: người dùng muốn "vừa hiện đại vừa pro" theo clip mẫu Xuân Diệu của kênh Cái Gì Cũng Biết. Kiểu này là tranh minh họa phẳng nhiều lớp có chuyển động, không phải 3D. Dùng bộ vẽ `ong-gia-bien-ca/ve.js` và mục "Tranh minh họa kênh sách" trong skill. Chưa có tên kênh: đừng tự đặt tên lên hình.
- Clip ngân hàng phải đúng nghề: khách tới quầy là người gửi khoản tiền lớn, người rút tiết kiệm, kế toán công ty tới giao dịch (không dùng chị bán bún, anh bán hàng làm khách). Không ghi chữ "tiền lớn" lên hình. Kế toán tới giao dịch, không ôm chứng từ. Banker làm việc trên máy tính: gõ máy, đối chiếu dữ liệu, tra soát, chấm báo cáo; ít sổ sách, giấy tờ. Màn hình máy tính luôn quay về người gõ: quay từ trước thì thấy lưng màn hình, muốn cho thấy màn hình thì đặt máy quay sau vai người gõ. Ngày cuối năm: má nhắn khoảng 20 giờ, khớp sổ xong khoảng 21 giờ.
- Clip chuyển tiền được khen "tạm được, dù chưa 3D lắm ở một số chỗ". Chỗ phẳng là do nền là ảnh, máy quay nhìn thẳng mặt, giấy và bảng mỏng, ánh sáng đều. Clip 3D sau: mỗi cảnh có ít nhất một vật thật ở gần ống kính và một vật ở giữa (không chỉ ảnh nền), máy quay vòng quanh hoặc đi xuyên qua cảnh, bảng và giấy có bề dày, một nguồn sáng chính lệch bên cho mặt và đồ vật có mảng tối, bóng đổ rõ dưới chân.
- Queenie làm việc với khách thì phải có chỗ giao dịch tại quầy: Queenie ngồi trong quầy có máy tính, khách ngồi hoặc đứng trước quầy. Không cho hai người đứng giữa sảnh trống. Phòng giao dịch phải có người: đồng nghiệp ở quầy bên đang gõ máy, khách khác đang giao dịch hoặc ngồi chờ, và họ cũng cử động.
- Hiệu ứng phải thấy rõ là hơn clip cũ, và mỗi clip có ít nhất hai hiệu ứng chưa từng dùng. Bộ `banker-thang-12/xin.js` là mã để dựa vào, không bê nguyên sang clip mới: chữ khối nện xuống theo từ đang đọc, tia lửa, vòng xung kích, sàn gương, máy lao vào vật rồi ra cảnh khác, khung hình chia dải.

Chữ:
- Phụ đề đặt thấp, khớp lời, không che nhân vật, không chữ nào đè chữ nào.
- Tiêu đề mở đầu hiện nhanh rồi nhường chỗ. Không ghi số tập.
- Chữ to, cân đối, đúng chính tả, không rớt một chữ xuống dòng, không tách từ ghép. Phụ đề không tô màu riêng từ khóa. Nhãn tên đặt cạnh đúng nhân vật.
- Phông Gilroy bắt buộc khi làm cho ngân hàng, còn lại tự chọn (chốt 26/12/2026). Kho này không có file phông Gilroy: cần thì nói người dùng gửi hoặc làm trên máy tính.

Lời và tiếng:
- Kể chuyện thân thiện, xưng "mình", gọi "bạn", từ dễ hiểu, có nhấn nhá, không đều đều. Câu kết riêng cho từng clip, không nói quá, không khẩu hiệu.
- Giọng đọc phải tươi, có sức sống. Người dùng chê giọng nam Đức Trí ở clip gan là "buồn ngủ quá": không dùng lại. Chọn giọng theo độ sôi nổi, không chỉ theo độ rõ; đổi giọng mới thì gửi mẫu ngắn cho người dùng nghe trước khi dựng cả clip. Giọng nam người dùng đã chọn: Hải Đăng và Adam.
- Từ tiếng Anh, tên riêng đọc chuẩn quốc tế; từ khó thì cho người dùng nghe trước. AI đọc "ây ai".
- Không bịa số liệu. Kiến thức phải kiểm chứng.
- Nhạc sôi động vừa đủ, luôn nhỏ hơn giọng. Người dùng chê "chưa sôi động" thì chỉnh bài đang dùng, không tự đổi bài khác.

Cách làm việc:
- Báo đúng sự thật: đang chạy hay đã dừng, khoảng mấy giờ xong. Không để người dùng chờ rồi mới nói bị lỗi.
- Được dạy điều gì thì ghi vào file này hoặc skill, áp dụng ngay, commit và push để phiên sau dùng.
- Repo có thể công khai: không đưa tài liệu ngân hàng, dữ liệu khách hàng, thông tin cá nhân vào đây. Clip cần những thứ đó thì nói người dùng làm trên máy tính.
- Clip nào cũng cho một Claude thứ hai (agent mới, không kể cho nó cách mình đã làm) soát độc lập trước khi giao: lượt một soát lời, tra nguồn trên mạng, làm trước khi tạo giọng; lượt hai soát khung hình đã xuất. Người dùng đã đồng ý việc này, không cần hỏi lại. Báo cho người dùng nó bắt được lỗi gì, đã sửa gì.
- Soát hình tối đa hai lượt, lượt đầu phải bắt hết lỗi. Người dùng đã bực cả hai kiểu: nhận bản còn lỗi rồi mới nghe sửa thêm, và "Soát hoài vậy. Sao ko rà hết trong các lần đầu".
  - Lượt một, trước khi xuất cả clip: chạy `soat-truoc.sh` của skill `clip-3d` (chưa tới 1 phút), mình và Claude thứ hai cùng soát theo bảng soát trong skill, sửa hết.
  - Lượt hai, sau khi xuất bản nhẹ: Claude thứ hai soát cả clip. Có lỗi nặng thì sửa, chỉ xuất lại đoạn sửa, tự xem lại đoạn đó rồi gửi. Lỗi nhỏ thì vẫn gửi và nói rõ. Không có lượt ba.
- Báo giờ xong là giờ người dùng cầm được clip, tính đủ xuất, soát, sửa, xuất lại; không báo riêng giờ xuất. Đo ở clip 60 giây: xuất cả clip khoảng 13 phút, một lượt soát khoảng 5 phút. Từ lúc dựng xong tới lúc gửi thì báo khoảng 40 phút. Trễ thì báo ngay kèm lý do.
- Chỉ xuất 1080p khi người dùng bảo, và chỉ từ đúng bản nhẹ họ đã xem. Có sửa gì sau bản đó thì gửi lại bản nhẹ trước.
- Giao clip xong: thêm một dòng vào `da-lam.md`.
