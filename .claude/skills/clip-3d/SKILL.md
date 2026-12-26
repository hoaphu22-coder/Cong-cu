---
name: clip-3d
description: Dựng clip hoạt hình 3D bằng three.js (nhân vật biết diễn, máy quay điện ảnh, xuất MP4). Dùng khi người dùng muốn làm clip 3D, hoạt hình 3D, nhân vật 3D, hoặc chỉ nói "làm clip", "làm video" mà không nêu kiểu khác, hoặc gửi link clip mẫu để học.
---

# Dựng clip 3D

Mẫu chạy được: `bo-nong-dap-xe/3d/` (`scene.js` là cảnh, `render.js` xuất phim) và `bo-nong-dap-xe/audio.py` (nhạc, tiếng động). Đọc mẫu trước, chép khung kỹ thuật, nhưng nghĩ nhân vật, bối cảnh, màu và góc máy mới cho mỗi clip.

## Thứ tự làm
0. Đọc `he-thong-video.md`, làm mục 3: ba ý, chọn một, ghi phiếu ý tưởng và bảng kịch bản hình vào `kich-ban.md` trong thư mục clip. Dựng thử 8–10 giây đoạn khó nhất, tự so với clip mẫu được khen.
1. Viết câu chuyện một đoạn ngắn: ai, muốn gì, chuyện bất ngờ gì, kết ra sao. Có giọng đọc thì lấy mốc giây của từng câu làm mốc cảnh.
2. Chụp khoảng 12 khung rải đều, ghép lưới, xem, sửa.
3. Clip tới 60 giây: làm trọn, soát theo mục "Soát trước khi xuất", xuất bản nhẹ, soát lượt hai, rồi gửi. Dài hơn: gửi mẫu 10–15 giây trước.
4. Xem lưới lại (dày hơn ở đoạn hành động nhanh), kiểm tra độ dài và âm lượng. Người dùng góp ý xong mới xuất bản cuối.

## Soát trước khi xuất
Sửa trên ảnh chụp mất vài giây, sửa sau khi xuất mất 13 phút. Clip chuyển tiền phải xuất ba lần vì bỏ qua bước này.
1. Chạy `.claude/skills/clip-3d/soat-truoc.sh <thư mục clip> <tạm>`. `render.js` phải ghi `INFO.cuts` vào `info.json` như `banker-chuyen-tien`.
2. Xem hết mọi ảnh `deu-*` và `cat-*`, không xem lưới nhỏ thay cho khung lớn. Đưa cùng bộ ảnh cho Claude thứ hai kèm bảng soát dưới đây.
3. Sửa hết một lượt, chạy lại công cụ, rồi mới xuất cả clip.

Bảng soát, rút từ lỗi thật đã mắc:
- Đồ cầm: điện thoại, con dấu, kính lúp, tờ giấy. Có thấy nắm tay không, tay có xuyên qua đồ không, đồ có rời tay lúc đang hành động không. Phóng to khung giữa động tác.
- Tay: cổ tay áo nằm đúng phía cẳng tay, không lộn ngược; tay không che mắt; đổi tư thế phải có vài khung chuyển.
- Vật bay: không đâm vào người, không đè lên chữ, không đổi chỗ hay cỡ trong một khung ở chỗ chuyển cảnh.
- Chữ trên hình: không sát mép, không bị tay hay vật che, dấu mộc không đè chữ khác.
- Nhân vật: không bị cắt nửa người ở mép khung; nét mặt hợp lời (nói chuyện xấu thì không cười); không đứng yên quá 2 giây.
- Chuyển cảnh: vật không biến mất trong một khung, không trắng xóa hai lần liền.
- Bối cảnh: phòng có trống người không, nhân vật có ở đúng chỗ làm việc không (giao dịch thì tại quầy, không đứng giữa sảnh), người ở nền có cử động không.
- Chiều sâu: cảnh có vật 3D thật ở gần và ở giữa không, hay chỉ là người đứng trước ảnh nền.
- Vạch lạ: đường kẻ sàn, nẹp mỏng dựng bằng khối bị kéo quá dẹt sẽ lóe vệt trắng đè lên người. Vẽ đường kẻ vào ảnh sàn thay vì dựng khối.
- Máy quay đi vòng: chữ và bong bóng ở giữa khung có thể trôi ra mép, soát lại từng khung có chữ.
- Nghĩa: người tắt tiếng có hiểu nhầm không (ví dụ tiền tới trường mà trông như con nhận tiền).
- Tiếng: từng câu ngắn phải to hơn tiếng động rõ rệt; chữ phụ đề không sáng sớm hơn tiếng.

## Không gian 3D thật
Người dùng chê nền ảnh phẳng là "chưa 3D lắm". Dựng phòng bằng khối, ảnh chỉ làm cảnh ngoài cửa kính. Mẫu: `banker-chuyen-tien/khong-gian.js` có quầy bo tròn, máy tính quay về người gõ, bàn phím nhún, ghế, chậu cây, hành lang vòm, phòng trọ; `phongGD` trong `scene.js` cho đồng nghiệp gõ máy, khách ngồi, người đi ngang. Dùng lại cách dựng, đổi hình dáng và màu cho clip mới.

## Hình
- Cả clip một phong cách. Một thế giới liền mạch có tiền cảnh, trung cảnh, hậu cảnh; tránh đặt vật trước bức tường trống.
- Nhân vật luôn làm một việc có mục đích, có lấy đà, va chạm, phản ứng nét mặt. Không lấy lắc lư hay khói bay làm chuyển động chính.
- Mỗi cảnh một góc máy có lý do: giới thiệu, cận chi tiết, cận mặt, toàn cảnh hành động, kết. Đổi cảnh bằng nối khớp (mã N trong `he-thong-video.md`, ít nhất hai lần mỗi clip) hoặc cắt dứt khoát, không mờ chồng.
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

### Bài học từ clip xương khớp
- Hai khối tròn cạnh nhau dễ bị nhìn thành mông hoặc ngực. Xương lớn dựng bằng `LatheGeometry` liền khối, không ghép quả cầu.
- Vật che chở hay va chạm phải có hình riêng của thứ được nói tới (não, tim, phổi), không chỉ có nhãn chữ.
- Chớp sáng chuyển cảnh không quá khoảng 60%, để không có khung trắng kín.
- Hàm hiệu ứng phải gọi trước mọi `return` sớm, không thì hiện sai khi xuất song song.

## Giọng đọc và nhạc
- Người dùng có gửi file giọng thì dùng file đó. Không có thì tạo bằng VieNeu, mặc định giọng `Mỹ Duyên` (nữ, miền Nam). Người dùng muốn giọng nam: dùng `Hải Đăng` (sáng, nhanh) hoặc `Adam` (trầm, nhiều nhấn nhá), người dùng đã chọn; đừng dùng `Đức Trí` (bị chê buồn ngủ). Viết câu bằng dấu ! để đọc tươi hơn, thu 6 lượt mỗi câu rồi lấy lượt máy nghe rõ nhất; Hải Đăng hay nuốt "rượu bia", "gan B" nên thu riêng câu đó. Số và chữ viết tắt viết theo cách đọc.
- Cài một lần mỗi phiên cloud: `python3 -m venv <tạm>/v && <tạm>/v/bin/pip install -q vieneu`
- Tạo giọng và mốc câu: `<tạm>/v/bin/python .claude/skills/clip-3d/giong.py loi.txt <tạm>/giong`. Làm bước này trước khi dựng hình; `moc.json` là mốc cảnh.
- Mạng cần mở: `huggingface.co`, `us.aws.cdn.hf.co`. Nhạc: tự tạo như `audio.py`, hoặc lấy ở `incompetech.com` và ghi tên tác giả. Openverse hay giới hạn lượt gọi.
- Nhạc phải nhỏ hơn giọng rõ rệt, chuẩn -14 LUFS.

## Học clip mẫu
1. Cài: `<tạm>/v/bin/pip install -q yt-dlp faster-whisper`. Chạy: `<tạm>/v/bin/python .claude/skills/clip-3d/hoc-mau.py <link hoặc file> <tạm>/mau`.
2. Xem mọi ảnh `luoi-*.jpg`, `cat-*.jpg` và đọc `phan-tich.json`. Lời do máy chép, hay sai tên riêng và chữ: đừng trích nguyên văn.
3. Rút 3–5 điều dùng được: câu mở, nhịp cảnh, cách máy đi, việc nhân vật làm, phụ đề, câu kết. Mỗi điều kèm mốc giây làm chứng.
4. Học cách làm, không chép: không dùng lại nhân vật, lời, nhạc, logo hay hình của người ta.
5. Trái lời dặn trong `CLAUDE.md` thì theo lời dặn. Điều dùng được cho nhiều clip thì ghi vào "Đã học" bên dưới rồi commit, push.
6. TikTok đổi máy chủ video theo lần tải. Bị chặn thì xin mở đúng máy chủ báo lỗi, hoặc nhờ người dùng gửi file. Không nghe được nhạc bằng tai, chỉ đo được độ to.

### Đã học
Từ một clip 3D giải thích chuyện khách sạn (135 giây, 55 lần cắt máy đếm được, trung bình 2,4 giây một cảnh):
- Mở bằng so sánh có số ngay câu đầu, chia đôi màn hình cho hai bên. Không chào, không giới thiệu.
- Mỗi câu một việc nhìn thấy được: "dọn phòng" thì nhân vật trải ga, "hư máy lạnh" thì máy bốc khói, hai thợ chở nhau xe máy tới.
- Ý trừu tượng biến thành đồ vật: ba cách là ba thẻ khóa số 1, 2, 3; hai nhà gần nhau là sợi dây đỏ nối hai nóc; nhiều nhà nhỏ là một tòa tháp xếp chồng.
- Đổi cỡ cảnh liên tục: cận mặt, cả phòng, cả thành phố. Máy lao nhanh có nhòe chuyển động để nối sang cảnh sau.
- Nhân vật thân tròn như lật đật, mặt đơn giản, một bộ đồng phục cho mỗi vai: dựng dễ mà nhận ra ngay.
- Ánh sáng đi từ ban ngày, hoàng hôn tới đêm theo mạch chuyện. Tông xanh ngọc và cam, tối bốn góc.
- Phụ đề một dòng ngắn, chữ đang đọc nằm trong ô trắng, số và từ khóa màu vàng (người dùng không muốn tô màu riêng từ khóa, đừng áp dụng phần này).
- Kết: gói lại một câu dễ nhớ, rồi hỏi người xem một câu có hai phía.

Từ hai clip hoạt hình hài công sở (ngủ trưa 56 giây, trễ giờ làm 45 giây; không lời, chỉ diễn). Nhiều khả năng hình do AI tạo video sinh ra (số đồng hồ nhảy sai "12:98:59"), không phải dựng bằng mã:
- Máy quay đứng ở chỗ đồ vật nhìn ra: trong hộp cơm (4–6 giây), trong ngăn kéo bàn (9–10 giây), dưới gầm giường xếp. Vành miệng đồ vật thành khung hình.
- Đổi cảnh bằng chính vật đang được lấy: nắp hộp hồng đậy kín ống kính rồi mở ra cảnh khác, gối trắng trùm ống kính rồi thành gối trên tay. Không cần hiệu ứng chuyển cảnh.
- Phóng đại cơ thể theo cảm xúc: tay kéo dài thành dây khi rút giường, má phồng to khi ăn, người bẹp trên gối rồi nảy lại, áo phao xẹp xuống sàn khi hụt tàu.
- Ống kính mắt cá (góc rất rộng, cong mép) cho cảnh hài và cảnh chạy; mặt sát ống kính, nền lao vùn vụt.
- Một khung trắng đen kiểu mực đúng lúc va chạm, chớp một nhịp rồi trả màu.
- Mỗi khoảng 2–3 giây một việc mới, có đứng yên một nhịp trước khi bùng nổ. Chỉ một mục tiêu cho cả clip (ngủ trưa, kịp giờ) nên tắt tiếng vẫn hiểu.
- Kết bằng cú lật: linh hồn cả văn phòng đều đang ngủ, camera sếp thấy hết, rồi sếp cũng ngủ; chấm công kịp giờ nhưng tay trống, ly sữa đậu nành đã văng mất.
- Mã 3D làm được: góc máy trong đồ vật, vật che ống kính, mắt cá, kéo giãn, khung mực. Mã không đạt được: da, tóc, vải, nét mặt mịn như phim. Muốn hình cỡ đó thì phải dùng AI tạo video.
- Canva đã kết nối có công cụ tạo video AI (mỗi lần 5–15 giây, có kiểu hoạt hình, nhận ảnh nhân vật làm mẫu). Dùng là tốn hạn mức AI của người dùng: phải hỏi và được đồng ý từng lần, không tự chạy.

Đã thử Canva một lần (26/12/2026, mèo ngủ trưa trên võng, 10 giây): lông, ánh sáng, sân nhà Việt Nam cỡ phim hoạt hình, khoảng 1–2 phút là xong, bản tải về 768×1344. Cách ra lệnh hiệu quả: tự tạo ảnh mẫu nhân vật và bối cảnh, 3 cảnh, mỗi cảnh một hành động và một cú máy, kiểu `3d-render`, động cơ `h3max`. Tiếng nhỏ (-23,6 LUFS), phải chỉnh lên -14. Tải file cần mạng `media.canva.com` (đã mở).
Lỗi AI tạo video hay mắc, phải soát từng khung: vật chính biến mất rồi tự hiện, đồ rơi còn dính dây, nhân vật và đồ đạc đổi dáng giữa các cảnh, khung nát sát chỗ cắt. Sửa bằng cắt dựng trước, khỏi tạo lại: bỏ khung nát, lấy vật từ khung nét ghép vào đường rơi, xóa dây bằng nền trung vị, nối chồng tiếng ở chỗ cắt (mẫu: `meo-trua-xoai/sua.py`). Khi ra lệnh nên tả rõ vật chính ở đâu trong từng cảnh.

Công cụ OpenMotion (`nexu-io/openmotion`, người dùng gửi clip giới thiệu): phần mềm miễn phí, tách video mẫu thành từng cảnh rồi dựng lại bằng HTML. Hợp với clip chữ, biểu đồ, giới thiệu sản phẩm; không tạo được nhân vật hoạt hình mịn như phim. Chưa cài. Các mô hình tạo ảnh, video đi kèm tính tiền riêng.

## Nhân vật dựng bằng mã đứng trong ảnh Canva (mẫu: `banker-chuyen-tien/`)
Cách làm khi người dùng muốn thêm ảnh Canva cho đẹp mà nhân vật vẫn phải đúng hình gốc của kênh:
- Tạo ảnh là tốn hạn mức: hỏi đúng số ảnh, được đồng ý mới làm. Ảnh nên trống giữa, sàn rộng, góc nhìn thẳng tầm mắt, không người, không chữ.
- Bản tải trực tiếp chỉ có ảnh nhỏ. Lấy ảnh to: sao một trang từ mẫu sẵn có, thay ảnh vào, rồi `export-design`.
- `mau.py` đổi tông ảnh theo bảng sắc độ, khỏi tạo lại ảnh.
- `phong.js` chiếu ảnh lên khối phòng (sàn, trần, tường), nên máy quay đi thật vào trong ảnh, nhân vật có bóng và phản chiếu trên sàn. Phải dò đường chân trời của ảnh (`yh`), không thì nhân vật như đứng lơ lửng.
- `maybay.js` gấp tờ giấy thành máy bay từng nếp, mở ngược lại được. `bang.js` là bảng lật chữ sân bay. Kính lúp phóng chữ thật nằm trong `scene.js`. Các thứ này đã dùng rồi, clip sau phải nghĩ cái khác.
- Mắt kiểu `to` của nhân vật nhìn trợn, dùng `mo` và nhướn mày.

## Máy quay điện ảnh (mẫu: `dom-dom/`)
- `dom-dom/may.js` dùng lại được cho clip khác: gộp 10 khung con mỗi khung để có nhòe chuyển động và xóa phông thật, tỏa sáng, chỉnh màu. Mỗi cảnh trả về vị trí máy, điểm nhìn, điểm nét, khẩu độ, lóe và `up` (đẩy hình lên chừa chỗ phụ đề).
- Chuyển cảnh: lao xuyên vào vật rồi ra thế giới khác, lia nhanh cùng chiều ở hai đầu chỗ cắt, đổi nét xa gần, cẩu máy. Mỗi kiểu một lần, có lý do theo lời.
- Mốc hình lấy từ mốc từng chữ (`moc.json`). Đổi lời là số thứ tự chữ đổi: soát lại mọi `w(câu, chữ)`.
- Sao và chấm sáng nhỏ bị xóa phông sẽ vỡ thành chùm chấm: ẩn sao, phóng to chấm và giảm sáng.
- Mắt, miệng, lông mày phải xoay ôm theo mặt cong, không thì nhìn nghiêng sẽ lòi ra.
- Giọng VieNeu lúc đúng lúc sai: mỗi câu đọc 4 lần, cho whisper nghe rồi chọn bản khớp nhất. Tránh chữ "tr".
- Thứ tự tiết kiệm: soát lời, tạo giọng, chụp khung, soát hình, rồi mới xuất cả clip (52 giây ở 720p mất khoảng 25 phút).

### Nhà máy đất nặn (mẫu: `gan/`)
- Ý trừu tượng về cơ thể: mỗi việc là một phòng, đánh số trên tường, máy quay đi thang máy từ phòng này xuống phòng kia. Có sẵn hàm dựng người, bác sĩ, bạn Gan, mặt biết diễn.
- Dùng `may.js` với cảnh sáng ban ngày: giảm đèn còn khoảng một nửa so với cảnh thường, không thì cháy.
- Cơ thể học phải đúng cả ở chi tiết phụ: vị trí so với xương sườn, bộ phận không tự mọc lại thì không được mất rồi hiện lại.
- Ống chích: kim hướng lên, không chĩa vào ai. Không dùng chữ thập đỏ.

Từ một clip chuyển động đồ họa (30 giây, trung bình 1,1 giây một cảnh). Mẫu chạy được: `banker-thang-12/nhip.js`, nhạc `nhac_nhip.py`; xuất bằng `VAO=nhip.js`:
- Chọn một vật nhỏ làm sợi dây xuyên clip (ở mẫu là cặp kính, ở kênh Chuyện Banker là bông hoa trắng của Queenie). Mở bằng cận vật đó trong tối, kết quay về nó để clip lặp liền.
- Nối cảnh bằng cách lao máy vào vật rồi lùi ra từ vật khác cùng hình, cùng màu, cùng chỗ (nhụy hoa thành tâm đồng hồ, 3,5–4,3 giây trong đoạn thử).
- Mọi cú cắt, chữ nện, đổi dáng rơi đúng phách nhạc. Chữ khối 3D rơi xuống, bẹp, nảy, tóe lửa, máy rung.
- Màn hình chia dải dọc: một nhân vật, mỗi dải một thế giới. Cột quay kiểu máy đánh số rồi khớp thành một hình.
- Khác mẫu: giữ một phong cách 3D, chỉ đổi ánh sáng và bối cảnh, vì người dùng không muốn lúc 3D lúc hình vẽ.

### Tranh minh họa kênh sách (mẫu: `ong-gia-bien-ca/`)
Học từ clip Xuân Diệu (407 giây, khổ ngang, 33 lần cắt, trung bình 12 giây một cảnh):
- Mở bằng câu thơ hay nhất, rồi hỏi "vì sao lại vội vàng?" kèm đồng hồ lớn (0–12 giây). Chào kênh sau câu hỏi.
- Vài bối cảnh dùng lại nhiều lần (vườn hồng, đồng hồ, sách mở, biển), mỗi bối cảnh một bảng màu trầm. Chữ có chân, dòng đầu trắng kem, dòng sau vàng nhạt.
- Phân tích chữ ngay trên hình: hai chữ "chân", "gần" nối nhau bằng nét cong (86–100 giây).
- Kết quay về câu mở đầu để trả lời câu hỏi.
Cách làm ở kênh mình:
- Vẽ bằng Canvas 2D: nhanh hơn 3D nhiều, 60 giây ở 720p xuất khoảng 1 phút. Lệnh: `PY=<tạm>/v/bin/python bash lam.sh <tạm>/ra <tạm>/ra.mp4`; bản đẹp thêm `WIDTH=1080 CRF=18`.
- `ve.js` có sẵn: người nhìn nghiêng tay chân tự gập, thuyền, cá kiếm, cá mập, bộ xương cá, sư tử, trời, mây, biển, nước bắn. `scene.js` có bàn gỗ và cuốn sách lật bìa: tranh lùi ra thành bìa, bìa mở, chui vào trang; kết gấp sách lại.
- Khác mẫu: khổ dọc, cảnh ngắn 2–6 giây, nhân vật diễn theo từng chữ thay vì tranh gần như đứng yên.
- Bài học: chữ nứt vỡ chỉ giữ 0,3 giây, lâu hơn thì giống hỏng phông. "Thắng" phải thấy hành động thắng (phóng lao trúng), không chỉ thấy cá nhảy. Dây phải xuyên qua nắm tay. Đồ vật dùng ở cảnh trước (cột buồm) phải còn ở cảnh sau.
- Nhiều lượt giọng, tự chọn và ghép: `giong_chon.py` (cách dùng ở đầu file). Giọng Mỹ Duyên hơi chậm: tốc độ 1,15–1,18.

## Giao hàng
- Nói thật phần chưa kiểm được, nhất là âm thanh chưa nghe bằng tai.
- Không đưa tài liệu nội bộ ngân hàng hay dữ liệu khách hàng vào repo.
- Commit mã nguồn và push ngay khi có bản duyệt được, vì máy cloud bị thu hồi.
