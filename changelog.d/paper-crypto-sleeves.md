---
bump: minor
title: Split crypto paper trading into long-term and short-term sleeves with a virtual order book
---
## vi
### Thêm mới
- **Tiền số ảo tách 2 ngăn Dài hạn và Ngắn hạn.** Ngăn Dài hạn tích luỹ theo lệnh giới hạn bậc thang, DCA và chốt lời từng phần, không cắt lỗ chặt; ngăn Ngắn hạn bắt nhịp hồi khi quá bán, có phanh lỗ ngày và tuần. Tài khoản Tiền số cũ giữ nguyên để đối chứng.
- **Bậc thang Dài hạn theo đúng tỷ trọng mục tiêu.** BTC 6.500 USD (2.000 ở 44.000; theo phân tích kỹ thuật: 1.500 ở 41.000, 2.000 ở 38.800, 1.000 ở 31.500; lệnh chờ giữ 26 tuần), ETH 2.500 USD khi BTC thực sự vượt lại MA50 (phải thấy BTC nằm dưới MA50 trước), 1.000 USD để dành cho DCA.
- **Lưới an toàn cho ngăn Dài hạn.** Chỉ mua định kỳ khi BTC trên MA50; BTC dưới MA50 thì đầu tư tối đa 60% ngăn; BTC dưới MA200 thì bán bớt về 60%; ngăn thấp hơn đỉnh 25% thì dừng mua và báo Telegram, tự mua lại khi BTC vượt MA50. Ngăn Ngắn hạn chỉ bắt nhịp hồi khi RSI dưới 20.
- **Sổ lệnh ảo.** Đặt, huỷ, xem lệnh giới hạn ảo trên tab Đầu tư ảo hoặc bằng lời qua công cụ `javis_paper_order`.

## en
### Added
- **Crypto paper trading gets Long-term and Short-term sleeves.** The long sleeve accumulates through a laddered limit book, DCA and partial profit taking with no tight stop; the short sleeve buys oversold bounces with daily and weekly loss brakes. The original Crypto account stays as a control.
- **The long-term ladder follows the target weights.** Bitcoin 6,500 USD (2,000 at 44,000; from the chart: 1,500 at 41,000, 2,000 at 38,800, 1,000 at 31,500; orders wait 26 weeks), Ethereum 2,500 USD once Bitcoin really crosses back above its MA50 (it must be seen under it first), 1,000 USD kept for the DCA.
- **Safety net for the long-term sleeve.** The weekly buy runs only while Bitcoin is above its MA50; under the MA50 at most 60% is invested; under the MA200 holdings are cut back to 60%; 25% under its peak it stops buying with a Telegram notice and resumes once Bitcoin is back above its MA50. The short-term sleeve buys bounces only at RSI 20 or lower.
- **Virtual order book.** Place, cancel and list virtual limit orders on the Paper trading tab or by chat through the `javis_paper_order` tool.
