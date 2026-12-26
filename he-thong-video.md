# Hệ thống làm video

Đọc file này trước khi nghĩ ý tưởng, mọi kênh. Gộp từ lời dặn của người dùng ở mọi phiên, bản "Hệ thống làm video" và "Sổ bài học" trên máy tính, cập nhật 26/12/2026. `CLAUDE.md` là luật; file này là cách nghĩ và kho chiêu.

Người dùng chê ngày 26/12/2026: "Ko thấy đổi mới sáng tạo nhiều. Copy là chính. Còn tinh thần các clip tiktok tôi đưa học xưa giờ thì ko thấy." Mọi bước dưới đây nhằm sửa đúng chỗ này.

## 1. Bốn trường phái: mỗi clip chọn đúng một
| Trường phái | Là gì | Khi nào dùng |
|---|---|---|
| A. Sa bàn 3D kể chuyện | Đồ vật hoặc mô hình diễn từng câu, có vật dẫn nối cảnh | Giải thích, kinh tế, khoa học, đời sống |
| B. Một chủ thể xuyên chất liệu | Một vật đi qua giấy, lụa, gốm, nước, đá; quy mô lớn dần; kết vòng về đầu | Văn hoá, lịch sử, khoa học |
| C. Điện ảnh cảnh thật | Hình thật đẹp, cắt khớp hình, ánh sáng kể chuyện | Chỉ khi có cảnh quay thật tốt |
| D. Đồ họa chữ hiện đại | Khung có luật riêng, chữ cực to, móc 3 giây | Danh sách, mẹo, câu trích, sách |

Theo kênh: Chuyện Banker là Queenie gốc với chiều sâu điện ảnh; 1.000 câu hỏi là A bằng đồ vật hoặc B; Chuyện ngàn năm là tranh đẹp với B hoặc C; kênh sách là D, C hoặc tranh nhiều lớp.

Claude mạnh ở đồ vật và con vật 3D, yếu ở người tự dựng. Ưu tiên kể bằng đồ vật: ghế trống là người vắng mặt, số liệu in thẳng lên vật.

## 2. Học kỹ thuật, không học ý
- Viết một câu "Ý này lấy từ đâu?". Nếu câu trả lời là clip mẫu đổi con vật, đổi xe hay đổi nhân vật thì bỏ. Ví dụ đã bị chê: thấy bồ nông đạp xe rồi làm cò trắng chạy xe máy.
- Hình rút từ nội dung: chủ đề này có đồ vật, chất liệu, tiếng động nào riêng? Kênh sách thì có giấy, mực, dải đánh dấu trang.
- Hình tự nói ra ý. Tắt tiếng và tắt chữ, người xem vẫn hiểu.
- Một màu mạnh cho nhân vật chính, thế giới còn lại dịu hơn.
- Vật tự đổi dáng thì mối nối cảnh có sẵn: tờ giấy đỏ thành mũ, túi, ô, cốc, trái tim.
- Việc xảy ra phải bất ngờ, không phải điều ai cũng đoán được.

## 3. Bước sáng tạo bắt buộc, làm trước khi viết mã
1. Xem `da-lam.md`. Liệt kê kiểu hình, màu, phụ đề, chuyển cảnh, câu kết đã dùng: 10 clip gần nhất không được trùng.
2. Có mạng thì xem 2–3 clip nhiều người xem cùng chủ đề để biết cái gì đã nhàm, rồi tránh.
3. Nghĩ ba ý khác hẳn nhau, mỗi ý một câu: vật hoặc nhân vật nào, làm việc gì, bất ngờ ở đâu, quy luật hình nào nối mọi cảnh.
4. Bỏ ý dễ đoán nhất. Bỏ ý trông giống clip mẫu hoặc clip cũ. Chọn một.
5. Ghi phiếu vào đầu file kịch bản:
   - Trường phái; clip mẫu dùng làm thước đo chất lượng.
   - Ý lấy từ đâu.
   - Quy luật hình duy nhất của clip.
   - Một kiểu mở đầu, khác clip liền trước.
   - Ít nhất hai cách nối cảnh N và hai kỹ xảo T.
   - Ít nhất hai hiệu ứng chưa từng dùng ở kho này.
6. Bảng kịch bản hình, mỗi câu một dòng: **ai hoặc vật gì làm gì → gây ra gì → nối sang cảnh sau bằng gì**, kèm mã chiêu.
7. Dựng thử 8–10 giây đoạn khó nhất. Đặt cạnh khung của clip mẫu đã được khen, xem ở cỡ 1080. Thua rõ thì sửa, chưa dựng tiếp.
8. Trước khi giao: mở khung đúng giây có chiêu đã ghi. Không thấy chiêu trên hình là chưa áp dụng. Claude thứ hai chấm thêm ba câu: ý có mới không, có giống clip mẫu hay clip cũ không, tắt tiếng có hiểu không.

## 4. Kiểu mở đầu (0–3 giây)
Vào thẳng tình huống, không chào, không giới thiệu. Nói rõ bối cảnh. Hai clip liền nhau không cùng kiểu.
Ảo giác góc máy · biến đổi bằng một động tác (lau, vuốt, lật) · gạch bỏ một danh sách · thí nghiệm trước mắt · nghịch lý nói thẳng với "bạn" · điều ai cũng hiểu lầm · con số đắt giá có nguồn · im lặng rồi một tiếng động · cảnh mâu thuẫn, lý do để tới cuối · mời đoán thử · tua nhanh thời gian.

## 5. Nối cảnh: ít nhất hai kiểu mỗi clip
Mắt người xem luôn bám vào một vật khi đổi cảnh.
| Mã | Cách nối |
|---|---|
| N1 | Mở khe: chủ thể trên nền đen, nền là dải mỏng mở dần đầy khung |
| N2 | Ô cửa: cảnh sau hiện qua ba ô rồi tràn khung |
| N3 | Vật hoá vật: vật A xoay thành vật B cùng tâm, cùng cỡ |
| N4 | Thế giới mới mở ra quanh vật đứng yên |
| N5 | Vật ở lại, nền sau lưng đổi đúng phách |
| N6 | Biểu tượng trong khung cuộn thành biểu tượng khác |
| N7 | Cắt khớp: cùng dáng, cùng chỗ, cùng cỡ, nơi khác (bánh xe thành miệng bình nước) |
| N8 | Tách đôi theo trục: vật trong cảnh chia đôi khung, hai nửa trượt ra lộ cảnh sau |
| N9 | Nét tự vẽ: mỗi cảnh một vật thật nối thêm một đoạn, cuối clip khép thành hình |

## 6. Kỹ xảo: hai hoặc ba mỗi clip
| Mã | Kỹ xảo |
|---|---|
| T1 | Thế giới đen trắng, chủ thể giữ màu, rồi bung màu đúng phách |
| T2 | Chữ cực to nằm sau lưng chủ thể |
| T3 | Một chủ thể đi xuyên nhiều chất liệu |
| T4 | Kết vòng về đúng khung mở đầu |
| T5 | Từ màn hình hay bản đồ phóng vào cảnh thật |
| T6 | Nhân bản một nhân vật trong một khung |
| T7 | Một vật nhận diện đi xuyên mọi cảnh |
| T8 | Từ trời xuống chi tiết, đường sáng tự vẽ, thẻ kính chú thích |
| T9 | Một nét sáng chạy liền qua 3–5 chất liệu, đổi màu, khép thành hình rồi lặng 1,5–2 giây |

T9 là nét vẽ có việc để làm, khác hẳn vệt sáng quét ngang mà người dùng cấm.

## 7. Chiêu dựng cảnh
| Mã | Chiêu |
|---|---|
| C1 | Mỗi câu là một việc xảy ra |
| C2 | Nhân vật diễn: lấy đà, co giãn, mũ và tay trễ nhịp |
| C3 | Vật dẫn nối cảnh: đốm sáng, sợi dây, món đồ bay |
| C4 | Máy bay xuyên sang nơi mới |
| C5 | Chia đôi khung để so sánh |
| C6 | Khái niệm thành cái máy có bộ phận chạy: cân, bập bênh, bơm, ròng rọc |
| C7 | Chuỗi nguyên nhân thành hàng đô-mi-nô |
| C8 | Bút viết ra đúng chữ, đúng biểu đồ đang đọc |
| C9 | Vật tự kể hậu quả: nứt, mất màu, sáng đèn, sập |
| C10 | Một ẩn dụ cho cả clip, mở ở đầu, khép ở cuối |
| C11 | Biến hình lớn ở cao trào |
| C12 | Ánh sáng đổi theo mạch chuyện |
| C13 | Cận sát rồi lùi ra đúng lúc kết quả hiện |

Muốn 3D đẹp như con bồ nông được khen (đo thật: chim khoảng 86 chi tiết, xe khoảng 111; bản bị chê mỗi trạm chỉ 4–14 khối):
- Vật chính từ 40 chi tiết trở lên. Thân uốn theo đường cong, không ghép khối tròn với hộp.
- Thế giới đủ bốn lớp sâu và có gió làm mọi thứ lay động.
- Ánh sáng nền lấy từ chính bầu trời của cảnh, thêm nắng chính, viền sáng sau lưng, chỉnh màu cuối.
- Một việc gây ra việc khác: gió cuốn nón, cò đớp nón, đem trả.

## 8. Lời
- Móc ở câu đầu, giữ một câu hỏi mở tới cuối, giữa chừng có một cú lật ("đó mới là một nửa câu chuyện").
- Ví von bằng đồ đời thường. Tự hỏi thay người xem rồi trả lời. Gọi lại hình ảnh đã dùng ở đầu.
- Nêu nguồn ngay trong lời khi có số liệu. Không nói "ý một, ý hai".
- Giọng gần như liền mạch; chỉ lặng trước cú lật. Cảm xúc nằm ở câu chữ, không kéo dài giọng.
- Kết bằng một câu đúc lại được, hoặc một mẹo dùng ngay. Kết trọn ý, không cụt, không lặp kiểu câu hỏi của clip trước.
- Khung cuối giữ ít nhất 3 giây và vẫn chuyển động.
- Clip mẹo hoặc danh sách: hiện ngay cả danh sách ở đầu, mỗi mục khoảng 5 giây hai ý, kết bằng bảng "bạn thuộc nhóm nào thì chọn cái nào".

## 9. Người dùng đã khen gì
| Clip | Vì sao hay |
|---|---|
| Chuỗi khách sạn, 2.833 phòng, kinh tế vỉa hè (Chiên da tình trái) | Nhân vật đồ chơi diễn từng câu; vật dẫn nối cảnh; giọng nhanh, liền |
| Con tôm, con ngựa, rồng, sợi chỉ đỏ, con cá | Một chủ thể xuyên nhiều chất liệu, lớn dần, kết vòng |
| Một tia sáng, cả Việt Nam | Tranh gần như tĩnh, nhưng một trục sáng nối mọi cảnh |
| Audi, Lexus | Nét mảnh tự vẽ dần qua nhiều thế giới, khép thành biểu tượng |
| Hồ sơ qua tuổi 35 (Chiên da tình trái) | Kể chỉ bằng đồ vật, không có người |
| Thầy chùa tôi là giang hồ | Câu đầu mâu thuẫn, gieo manh mối, lật ở cuối |
| Truyện tranh người bán xe | Câu hỏi khó, trả lời tử tế, lần sau ấm hơn lần trước |
| Clip của mình: chuối làm chín trái cây; đoạn lạc đà Nhà giả kim; ánh sáng tách bảy màu; bồ nông 3D | Vật có mặt tự diễn; hình diễn đúng cơ chế, việc này gây ra việc kia |

## 10. Người dùng đã chê gì
Người tự dựng bằng khối · mắt ghê · ảnh thật ghép hoạt hình · hình mờ · toàn cảnh xa · icon phẳng, chấm vàng · máy lướt trên ảnh tĩnh không có quy luật nối · nghiêng một bên · quá nhanh hoặc chậm lê thê · dựng một cục rồi để không · tiêu đề đứng lâu · giọng nghẹn, giọng đều · nhiều giọng nhân vật · đọc sai ch/tr và tiếng Anh · giới thiệu tập sau · câu ký cuối clip · nền xanh có vòng tròn, sóng vòng · vệt sáng quét ngang · kho cảnh có sẵn ghép lại · học xong để đó.

## 11. Theo kênh
- **Chuyện Banker:** 60–90 giây, tối đa 100. Một giọng Mỹ Duyên. Queenie giữ nguyên, chỉ đổi phụ kiện. Khung kể đã nghiên cứu: một ngày theo mốc giờ; thang mức độ; câu chuyện ba hồi có lật (không dựng đồng nghiệp xấu); sơ đồ dòng tiền; phóng viên cầm micro. Ba cảnh cận đồ vật trước khi nói. Cắt sang mặt người nghe.
- **1.000 câu hỏi tại sao:** 60–150 giây. Mỗi ý kiến thức hai nguồn. Vật chính có mặt và biết diễn.
- **Chuyện ngàn năm:** tối đa 3 phút. Theo sử chính thống và sách giáo khoa, đúng dòng thời gian, phân biệt sử với truyền thuyết. Một giọng. Không hẹn tập sau, trừ khi hai tập gắn chặt.
- **Kênh sách:** nhân vật đồng nhất trong loạt bài, kết bằng câu hỏi mở nhẹ, không câu ký cuối. Có thể không thuyết minh. Không chép nguyên văn sách dài.

## 12. Công cụ
- Mặc định: three.js trên cloud, miễn phí. Bộ hiệu ứng có sẵn là điểm bắt đầu, không phải kiểu hình: dùng lại mã, không dùng lại vẻ ngoài.
- Cảnh cần người thật hoặc kiểu Pixar: mã không đạt, cần công cụ tạo video AI (Canva). Tốn hạn mức nên hỏi người dùng trước.
- Định nghĩa gốc các mã kiểu mở đầu H4–H6 và bảng `da-dang.md` chỉ có trên máy tính, chưa chép được. Đừng bịa, dùng danh sách ở mục 4.
