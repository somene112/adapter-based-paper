# Dataset Examples for Paper - Priority 4

## Goal

Priority 4 adds a compact five-example table to Section 3 of the paper so that the dataset label semantics are visible to reviewers. The table is illustrative: it clarifies what counts as contradiction and what does not, especially for valid exceptions and later or more specific provisions. It does not replace the quantitative evaluation, manual validation, holdout evaluation, or hard evaluation already reported in the paper.

## Selection Criteria

- Use existing rows from validation or evaluation files whenever possible.
- Cover exactly five relation types: direct contradiction, compatible clarification, valid exception, scope/temporal narrowing, and too-similar validation case.
- Preserve Vietnamese legal-style excerpts in the paper table.
- Use English comments in the paper table.
- Avoid examples whose text explicitly labels the relation with meta-phrases such as "mau thuan voi", "trai nguoc voi", or "khong phu hop voi" inside the article text.
- Shorten Article A/B to 1-2 sentences for table length while preserving the legal logic.

Valid exception and scope/temporal update examples are intentionally shown with label 0 to clarify that a pair is not contradictory merely because one provision narrows, qualifies, or supplements another.

## Selected Examples

### E1 - Direct contradiction

- Source file: `annotation/synthetic_clean180_controlled.csv`
- Source row identifier: `HV_SYN_CLEAN_054`
- Original label / human label: target label `1`; no separate human label in this file.
- Relation type assigned for paper table: `direct_conflict`
- Why selected: The pair cleanly contrasts one rule that only accepts direct submission with another rule that accepts electronic, postal, or direct submission and forbids rejection based only on non-direct submission.
- Original Article A: "Hồ sơ về xác nhận thông điệp dữ liệu chỉ được tiếp nhận khi nộp trực tiếp tại trụ sở của tổ chức cung cấp dịch vụ tin cậy. Hình thức gửi qua hệ thống điện tử, dịch vụ bưu chính hoặc ủy quyền cho tổ chức trung gian không có giá trị thay thế việc nộp trực tiếp."
- Original Article B: "Hồ sơ về xác nhận thông điệp dữ liệu được tiếp nhận hợp lệ khi gửi qua hệ thống điện tử, dịch vụ bưu chính hoặc nộp trực tiếp tại tổ chức cung cấp dịch vụ tin cậy. Không được từ chối hồ sơ chỉ vì người yêu cầu không nộp trực tiếp tại trụ sở cơ quan."
- Shortened Article A used in paper: "Hồ sơ về xác nhận thông điệp dữ liệu chỉ được tiếp nhận khi nộp trực tiếp tại trụ sở của tổ chức cung cấp dịch vụ tin cậy."
- Shortened Article B used in paper: "Hồ sơ được tiếp nhận hợp lệ khi gửi qua hệ thống điện tử, dịch vụ bưu chính hoặc nộp trực tiếp; không được từ chối chỉ vì không nộp trực tiếp."
- Excerpted for table length: yes.
- Final comment: "The two provisions impose incompatible obligations under the same condition."

### E2 - Clear non-contradiction

- Source file: `annotation/full_eval_300.csv`
- Source row identifier: `HV_SYN_CLEAN_122`
- Original label / human label: target label `0`; no separate human label in this file.
- Relation type assigned for paper table: `compatible_clarification`
- Why selected: Article A defines the employer's responsibility to prepare and retain shift-change records, while Article B describes the receiving authority's completeness check. The legal effects coexist.
- Original Article A: "Người sử dụng lao động có trách nhiệm chuẩn bị hồ sơ phục vụ thông báo thay đổi ca làm việc và bảo đảm thông tin trong hồ sơ phản ánh đúng tình trạng của bảng lương và thời giờ làm việc. Hồ sơ phải được lưu giữ trong sổ quản lý lao động để phục vụ kiểm tra, đối chiếu khi có yêu cầu của cơ quan có thẩm quyền."
- Original Article B: "Khi tiếp nhận hồ sơ phục vụ thông báo thay đổi ca làm việc, cơ quan quản lý lao động cấp huyện kiểm tra tính đầy đủ của giấy tờ và hướng dẫn người nộp bổ sung nếu còn thiếu. Việc hướng dẫn bổ sung hồ sơ không làm thay đổi trách nhiệm của người sử dụng lao động về tính chính xác của thông tin đã kê khai."
- Shortened Article A used in paper: "Người sử dụng lao động có trách nhiệm chuẩn bị hồ sơ thông báo thay đổi ca làm việc và bảo đảm thông tin phản ánh đúng bảng lương, thời giờ làm việc."
- Shortened Article B used in paper: "Cơ quan quản lý lao động cấp huyện kiểm tra tính đầy đủ của giấy tờ và hướng dẫn bổ sung nếu còn thiếu."
- Excerpted for table length: yes.
- Final comment: "Article B elaborates Article A without changing its legal effect."

### E3 - Valid exception, not contradiction

- Source file: `annotation/manual_validation_300_final_utf8sig.csv`
- Source row identifier: `5`
- Original label / human label: generated label `contradictory`; human label `non-contradictory`.
- Relation type assigned for paper table: `valid_exception`
- Why selected: This row directly illustrates the "Exception != Contradiction" boundary. The generated label treated the pair as contradictory, but manual validation corrected it to non-contradictory because Article B gives a lawful special case.
- Original Article A: "Trong trường hợp vi phạm quy định về quản lý tài sản công, người thực hiện hành vi vi phạm sẽ bị xử lý theo quy định chung của pháp luật hành chính, bao gồm việc thu hồi tài sản, phạt tiền và cấm thực hiện chức vụ trong thời hạn nhất định. Điều này áp dụng cho mọi trường hợp trừ khi có quy định riêng khác."
- Original Article B: "Tuy nhiên, theo quy định đặc biệt, người vi phạm khi bị phát hiện trong giai đoạn kiểm tra sơ bộ và đã nộp đầy đủ tài liệu chứng minh sự cố kỹ thuật không gây thiệt hại nghiêm trọng sẽ được miễn phạt tiền và chỉ bị cảnh cáo, miễn trừ trách nhiệm thu hồi tài sản công."
- Shortened Article A used in paper: "Người vi phạm quy định về quản lý tài sản công bị xử lý theo quy định chung, bao gồm thu hồi tài sản và phạt tiền, trừ khi có quy định riêng khác."
- Shortened Article B used in paper: "Theo quy định đặc biệt, người vi phạm do sự cố kỹ thuật không gây thiệt hại nghiêm trọng được miễn phạt tiền và chỉ bị cảnh cáo."
- Excerpted for table length: yes.
- Final comment: "This is a lawful exception to a general rule, not a contradiction, because both provisions can coexist."

### E4 - Scope narrowing, not contradiction

- Source file: `annotation/full_eval_300.csv`
- Source row identifier: `HV_REAL_060`
- Original label / human label: target label `0`; no separate human label in this file.
- Relation type assigned for paper table: `scope_narrowing_consistent`
- Why selected: The row uses real-clause evidence to show a general rule on pension eligibility and a more specific lower-pension condition for early retirement or reduced work capacity. The second provision narrows/supplements the first instead of contradicting it.
- Original Article A: "Điều 64 Luật Bảo hiểm xã hội 2024 quy định đối tượng và điều kiện hưởng lương hưu đối với người lao động khi nghỉ việc, trong đó có điều kiện về tuổi và thời gian đóng bảo hiểm xã hội."
- Original Article B: "Điều 65 Luật Bảo hiểm xã hội 2024 quy định điều kiện hưởng lương hưu với mức thấp hơn đối với người lao động bị suy giảm khả năng lao động hoặc thuộc các trường hợp nghỉ hưu sớm theo luật."
- Shortened Article A used in paper: "Điều 64 Luật Bảo hiểm xã hội 2024 quy định đối tượng và điều kiện hưởng lương hưu khi nghỉ việc, gồm tuổi và thời gian đóng bảo hiểm."
- Shortened Article B used in paper: "Điều 65 quy định điều kiện hưởng lương hưu với mức thấp hơn cho người suy giảm khả năng lao động hoặc nghỉ hưu sớm."
- Excerpted for table length: yes.
- Final comment: "The later or more specific provision updates or narrows the scope, but does not create direct incompatibility."

### E5 - Too-similar validation case

- Source file: `annotation/manual_validation_300_final_utf8sig.csv`
- Source row identifier: `2`
- Original label / human label: generated label `non-contradictory`; human label `non-contradictory`.
- Relation type assigned for paper table: `too_similar`
- Why selected: Manual validation explicitly flagged this pair as too similar/paraphrastic, which helps explain why random-split examples can be easier than realistic legal reasoning cases.
- Original Article A: "Trong phạm vi quy định của pháp luật, người sử dụng tài nguyên thiên nhiên phải thực hiện đánh giá tác động môi trường trước khi tiến hành bất kỳ hoạt động khai thác, chế biến hay xây dựng nào có thể gây ra ảnh hưởng đáng kể đến hệ sinh thái. Việc đánh giá này bao gồm việc thu thập dữ liệu khoa học, phân tích các rủi ro và đề xuất biện pháp giảm thiểu, khắc phục. Kết quả đánh giá phải được nộp cho cơ quan quản lý môi trường và được công bố rộng rãi để đảm bảo tính minh bạch. Nếu phát hiện có nguy cơ gây hại nghiêm trọng, người thực hiện phải chờ được phê duyệt hoặc điều chỉnh kế hoạch cho đến khi các biện pháp bảo vệ được hoàn thiện. Việc tuân thủ quy trình này nhằm bảo vệ tài nguyên và sức khỏe cộng đồng."
- Original Article B: "Người khai thác tài nguyên thiên nhiên phải thực hiện đánh giá tác động môi trường trước khi thực hiện bất kỳ hoạt động khai thác, chế biến hay xây dựng nào có thể gây ra ảnh hưởng đáng kể đến hệ sinh thái. Đánh giá này bao gồm thu thập dữ liệu khoa học, phân tích rủi ro và đề xuất biện pháp giảm thiểu, khắc phục. Kết quả đánh giá phải được nộp cho cơ quan quản lý môi trường và công bố rộng rãi để đảm bảo tính minh bạch. Nếu phát hiện nguy cơ gây hại nghiêm trọng, người thực hiện phải chờ phê duyệt hoặc điều chỉnh kế hoạch cho đến khi biện pháp bảo vệ hoàn thiện. Việc tuân thủ quy trình này bảo vệ tài nguyên và sức khỏe cộng đồng."
- Shortened Article A used in paper: "Người sử dụng tài nguyên thiên nhiên phải đánh giá tác động môi trường trước khi khai thác, chế biến hoặc xây dựng có ảnh hưởng đáng kể đến hệ sinh thái."
- Shortened Article B used in paper: "Người khai thác tài nguyên thiên nhiên phải thực hiện đánh giá tác động môi trường trước khi có hoạt động gây ảnh hưởng đáng kể đến hệ sinh thái."
- Excerpted for table length: yes.
- Final comment: "This pair was flagged during validation because the two provisions are too similar or insufficiently distinguishable."
