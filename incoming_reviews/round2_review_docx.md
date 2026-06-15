# Round-2 Review: Docx (Vietnamese)

**Source file:** `Phản biện cho ICMEET-Bài Lightweight Vietnamese Legal Contradiction Detection via.docx`  
**Extracted:** 2026-06-15  
**Role claimed:** Peer reviewer for ICMEET (Springer LNEE, Scopus indexed)  
**Recommendation:** Major Revision

---

## Tóm tắt quyết định (Decision Summary)

Khuyến nghị: **Major Revision**  
Không đủ mạnh để Accept ngay. Tuy nhiên cũng chưa đến mức Reject.  
Lý do: Bài toán có ý nghĩa. Thực nghiệm khá đầy đủ. Nhưng novelty học thuật còn yếu. Dữ liệu chưa đủ tin cậy để chống lại các phản biện khó. Một số kết luận đang được phát biểu mạnh hơn bằng chứng hiện có.

---

## 1. Độ trùng lặp kết quả (Result Overlap)

**Mức độ:** Trung bình

Không thấy dấu hiệu sao chép trực tiếp. Tuy nhiên:
- E5 embedding + Adapter + FiLM + Pairwise Fusion là các thành phần đã rất phổ biến
- [hA; hB; hA−hB; hA⊙hB] là fusion kinh điển trong NLI
- Không phải plagiarism nhưng có nguy cơ "incremental engineering" — ghép các module đã biết thành pipeline mới
- Đây là điểm yếu về novelty

**Điểm: 6.5/10**

---

## 2. Tài liệu tham khảo và dẫn chứng

**Nhìn chung chính xác.** BERT, RoBERTa, Legal-BERT, ContractNLI, CUAD, LegalBench, PhoBERT, E5, AdapterFusion, FiLM — tất cả đều đúng.

**Vấn đề - Thiếu các hướng nghiên cứu:**
- Sentence-BERT
- SimCSE
- Legal-RoBERTa
- DeBERTa NLI
- Cross-Encoder vs Bi-Encoder

Nếu là bài contradiction detection thì reviewer NLP sẽ mong đợi các citation này.

**Điểm: 8/10**

---

## 3. Bài do người viết hay AI viết?

**Ước lượng:** Human 40–60%, AI 40–60%

Dấu hiệu human: nhiều đoạn tự phê bình (label noise, leakage, Jaccard 0.89, topic holdout yếu). Dấu hiệu AI: văn phong GPT ("This distinction matters...", "The more important finding is...", "Therefore...", "This suggests...").

---

## 4. Format có đúng ICMEET không?

- Title, abstract, keywords, numbered references: đúng Springer style
- **Vấn đề: 14 trang.** ICMEET yêu cầu camera-ready thường 10–12 trang
- Thiếu ORCID
- Thiếu author email trong bản PDF (nếu anonymous submission thì không vấn đề)

**Điểm: 8/10**

---

## 5. Tính mới (Novelty)

**Đây là điểm yếu nhất.**

Novelty thực sự theo reviewer: (A) Vietnamese Legal Contradiction Dataset và (B) đánh giá deployment của cached embedding. AFP không đủ mạnh để là contribution chính.

Nếu reviewer hỏi "What is mathematically novel?" — rất khó trả lời. Projection + Adapter + Fusion đều đã tồn tại.

**Điểm: 5.5/10**

---

## 6. Giới hạn kết quả

Tác giả đã nêu nhiều giới hạn — reviewer đồng ý. Nhưng còn thiếu:
- Chưa chứng minh khả năng trên luật thật — chủ yếu là synthetic
- Manual validation: không rõ mấy annotator, không có inter-annotator agreement
- Chưa có statistical significance test cho 0.9927 vs 0.9923 (chênh 0.0004)
- Chưa đánh giá cross-domain (luật thật, nghị định, thông tư)

---

## 7. Data có tin cậy không?

**Trung bình khá**

Tác giả đã làm: filtering, leakage check, manual validation. Nhưng:
- 150 mẫu kiểm tra trên 10000 mẫu là hơi ít *(lưu ý: thực tế là 300 mẫu)*
- Manual validation: 12/150 wrong labels ≈ 8% *(thực tế 21/300 = 7%)*
- Exception ≠ Contradiction — generator đang coi nhiều exception là contradiction. Tác giả thừa nhận.

**Điểm: 6.5/10**

---

## 8. Model sử dụng có phù hợp không?

**Có.** multilingual-e5-base là lựa chọn hợp lý. PhoBERT cũng là baseline hợp lý.

Nhưng thiếu: SBERT, SimCSE, Cross-Encoder, DeBERTa để chứng minh AFP thực sự mạnh.

**Điểm: 8/10**

---

## Nhận xét cuối cùng (Final Comments)

**Strengths:**
- Interesting Vietnamese legal NLP problem
- Comprehensive experimental evaluation
- Manual validation and leakage analysis are appreciated
- Efficient deployment-oriented architecture

**Weaknesses:**
- Limited methodological novelty
- Dataset mainly synthetic
- Contradiction definition partially conflates contradiction and exception
- No significance testing *(addressed in revised version)*
- Limited real-world legal evaluation
- Very small gain over PhoBERT (0.0004 F1)

**Score summary:**

| Criterion | Score |
|---|---|
| Novelty | 5.5/10 |
| Technical Quality | 7.5/10 |
| Experiments | 8/10 |
| Dataset Reliability | 6.5/10 |
| Writing | 8.5/10 |
| **Overall** | **7/10** |

**Recommendation: Major Revision**

Các yêu cầu sửa chính:
1. Bổ sung phân tích statistical significance
2. Làm rõ định nghĩa legal contradiction vs exception
3. Tăng đánh giá trên dữ liệu pháp luật thật
4. So sánh thêm với các baseline embedding/NLI hiện đại
5. Giảm phát biểu quá mạnh về F1=0.9927 trên synthetic data
6. Làm rõ đóng góp mới của AFP so với pairwise fusion truyền thống

---

## Notes for Phase 2 Synthesis

This is the only available round-2 review (one file, not two). The expected `chatgpt_review_round2.md` and `claude_review_round2.md` were not found; the `uploads_tmp/` directory was empty.

Issues from this review that overlap with the 18 pre-specified camera-ready phases:
- **Phase 3:** Email rendering (reviewer noted "thiếu author email" — consistent with render bug)
- **Phase 4:** Title framing ("lightweight" scope concern aligns with novelty weakness)
- **Phase 5:** AFP clarity ("làm rõ đóng góp mới của AFP so với pairwise fusion")
- **Phase 9/10:** Real-clause wording (reviewer notes limited real-world evaluation)
- **Phase 12:** References (reviewer notes missing SBERT, SimCSE, DeBERTa — these are already cited in §2 as related work)
- **Page count:** Reviewer says 14 pages but current paper is 12 pages (resolved in prior session)
- **Statistical significance:** Reviewer notes missing tests — already fixed (McNemar + bootstrap added in session 1)
