# Pipeline record contract v1
Every stage artifact contains: contract (exact stage output ID), version, episode_id, stage_id, status (DRAFT|PASS|HOLD|AWAITING_USER_VOICE|NOT_RUN), input_refs, source_refs, method_refs (pinned repo/path), payload, assumptions, evidence (claim ID + source + locator + verified status), unresolved, QA (checks actually performed, result, reviewer). PASS requires real evidence and no unresolved blocking issue. Preserve prior records; revise with a new revision rather than overwrite evidence. All stages may read prior records and authoritative channel context, not just immediate input. The raw input is immutable. Distinguish source observation from interpretation. Outputs with no external factual claim may have empty evidence. Voice requires actual file. No fabricated metrics or approval.

## Kịch bản KHAI MỞ

Các trường dưới đây áp dụng cho bản ghi PASS. Mỗi bước đọc các bản ghi đã qua kiểm tra của cùng tập.

| Bước | Dữ liệu cần có |
| --- | --- |
| 01 · Nguyên liệu | Giữ nguồn và ngữ cảnh. Chỉ phân tích dữ liệu đã nhận. |
| 02 · Khoảng trống tâm lý | Trong `payload`, ghi `current` (niềm tin hoặc cách làm hiện tại), `desired` (điều khách hàng muốn) và `gap` (điểm mù hoặc rào cản). Phân biệt tín hiệu thật với suy luận. |
| 03 · Đề xuất ý tưởng | `payload.ideas` gồm nhiều phương án có `id` và `text` riêng. Mỗi ý tưởng phải giải quyết khoảng trống đã nêu. |
| 04 · Cụ thể hóa ý tưởng | `payload.idea_id` tham chiếu một ý tưởng đã đề xuất. Mô tả thay đổi nhận thức dự kiến và giả định cần kiểm tra. |
| 05 · Thiết kế giá trị | `payload.value` nêu việc người xem sẽ tự làm được và cách nhận ra kết quả. |
| 06 · Các phương án hook | `payload.hooks` gồm ít nhất hai cách mở khác nhau cho cùng giá trị. Mỗi cách có `id` và `text`. Trình bày giá trị và nguyên văn các hook cho Human. Dừng chờ lựa chọn. |
| 07 · Tìm bằng chứng | Sau khi Human chọn, dùng `payload.hook_id` đã chọn. Kiểm tra cả phản chứng. Trong `evidence` cần có nguồn đã kiểm tra với `claim_id`, `source`, `locator` và `verified` bằng true. Nếu chưa chứng minh được lời hứa, ghi HOLD. |
| 08 · Viết kịch bản | Chỉ viết khi 07 PASS. Dùng `payload.hook_id` đã chọn và `payload.opening` đúng nguyên văn. Đối chiếu từng tuyên bố với nguồn. |
| 09 · Biên tập | Kiểm tra lại lời mở, giá trị đã hứa và nội dung được chứng minh trước khi chuyển cho người thu âm. |

Ví dụ minh họa cho riêng trường `payload` ở bước 06, với giá trị giúp người xem tự phát hiện thông tin còn thiếu khi giao việc cho AI.

```json
{
  "hooks": [
    {"id": "A", "text": "Bạn sửa câu lệnh ba lần rồi mà AI vẫn hiểu sai việc?"},
    {"id": "B", "text": "Nếu giao việc này cho đồng nghiệp, bạn sẽ nói thêm điều gì mà chưa nói với AI?"}
  ]
}
```

Khi bằng chứng bác bỏ lời hứa, quay lại bước sớm nhất cần sửa. Thay đổi từ bước 06 trở về trước sẽ xóa lựa chọn hiện hành và yêu cầu Human chọn lại. Giữ lịch sử quyết định trong nhật ký.
