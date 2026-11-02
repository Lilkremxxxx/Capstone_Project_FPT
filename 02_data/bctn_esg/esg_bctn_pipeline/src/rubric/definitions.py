from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class IndicatorDefinition:
    id: str
    pillar: str  # 'E', 'S', 'G'
    name: str
    description: str
    sources: List[str]
    level_0: str
    level_1: str
    level_2: str
    level_3: str

RUBRIC_INDICATORS: Dict[str, IndicatorDefinition] = {
    # -------------------------------------------------------------
    # PILLAR E: ENVIRONMENTAL (E01 - E06)
    # -------------------------------------------------------------
    "E01": IndicatorDefinition(
        id="E01",
        pillar="E",
        name="Kiểm kê và Công bố Phát thải KNK (GHG Inventory & Disclosure)",
        description="Đo lường mức độ công bố phát thải trực tiếp (Scope 1) và gián tiếp (Scope 2) theo giao thức GHG Protocol / ISO 14064.",
        sources=["CSI 2025 - E1.1", "GRI 305-1, 305-2", "Heliyon 2024 (Table 1 - ENV1)"],
        level_0="Không công bố bất kỳ thông tin nào về khí nhà kính hay phát thải carbon.",
        level_1="Công bố định tính chung về giảm phát thải hoặc cam kết bảo vệ bầu khí quyển mà không có số liệu.",
        level_2="Công bố số liệu định lượng cụ thể về Scope 1 hoặc Scope 2 (tấn CO2e) cho năm báo cáo.",
        level_3="Công bố đầy đủ cả Scope 1 và Scope 2 có chuỗi so sánh nhiều năm, phương pháp tính toán hoặc có bảo đảm độc lập."
    ),
    "E02": IndicatorDefinition(
        id="E02",
        pillar="E",
        name="Tiêu thụ Năng lượng và Hiệu quả (Energy Consumption & Efficiency)",
        description="Công bố tổng lượng năng lượng tiêu thụ (điện, nhiên liệu hóa thạch) và các sáng kiến tiết kiệm năng lượng.",
        sources=["CSI 2025 - E1.2", "GRI 302-1, 302-4", "Heliyon 2024 (ENV2)"],
        level_0="Không công bố thông tin về tiêu thụ điện, xăng dầu hoặc năng lượng.",
        level_1="Tuyên bố định tính về chủ trương tiết kiệm điện, sử dụng thiết bị hiệu suất cao.",
        level_2="Công bố số liệu tiêu thụ năng lượng cụ thể (kWh điện, lít nhiên liệu hoặc MJ).",
        level_3="Công bố chỉ số cường độ năng lượng trên doanh thu/sản phẩm và mức tiết giảm so với kỳ trước."
    ),
    "E03": IndicatorDefinition(
        id="E03",
        pillar="E",
        name="Thực hành Năng lượng Tái tạo (Renewable Energy Practices)",
        description="Đo lường việc đầu tư, lắp đặt hoặc sử dụng các nguồn năng lượng sạch (điện mặt trời, điện gió, sinh khối).",
        sources=["CSI 2025 - E1.3", "GRI 302-1(b)", "Heliyon 2024 (ENV3)"],
        level_0="Không công bố thông tin về năng lượng tái tạo.",
        level_1="Nêu chủ trương nghiên cứu hoặc định hướng sử dụng năng lượng sạch.",
        level_2="Có dự án thực tế: công bố công suất lắp đặt hoặc sản lượng điện mặt trời mái nhà/năng lượng sạch sử dụng.",
        level_3="Công bố tỷ lệ năng lượng tái tạo trong tổng cơ cấu tiêu thụ và lộ trình chuyển đổi dài hạn."
    ),
    "E04": IndicatorDefinition(
        id="E04",
        pillar="E",
        name="Quản lý Nước và Chất thải (Water and Waste Management)",
        description="Chính sách và số liệu tuần hoàn nước, xử lý nước thải, phân loại chất thải nguy hại và chất thải sinh hoạt.",
        sources=["CSI 2025 - E2.1, E2.2", "GRI 303, GRI 306", "Heliyon 2024 (ENV4)"],
        level_0="Không công bố thông tin về nước và chất thải.",
        level_1="Tuyên bố tuân thủ quy định xả thải và bảo vệ nguồn nước.",
        level_2="Công bố số liệu khối lượng tiêu thụ nước (m3) hoặc khối lượng chất thải xử lý (tấn).",
        level_3="Công bố tỷ lệ nước tuần hoàn, tỷ lệ chất thải được tái chế và số liệu so sánh nhiều năm."
    ),
    "E05": IndicatorDefinition(
        id="E05",
        pillar="E",
        name="Tuân thủ Pháp luật và Rủi ro Môi trường (Environmental Risks & Compliance)",
        description="Đánh giá rủi ro biến đổi khí hậu, hệ thống quản lý môi trường (ISO 14001) và việc chấp hành chế tài môi trường.",
        sources=["CSI 2025 - E3.1", "GRI 2-27", "Heliyon 2024 (ENV5)"],
        level_0="Không công bố thông tin về tuân thủ hay rủi ro môi trường.",
        level_1="Cam kết tuân thủ Luật Bảo vệ Môi trường và các quy chuẩn quốc gia.",
        level_2="Công bố việc áp dụng chứng chỉ ISO 14001 hoặc xác nhận không có án phạt vi phạm môi trường.",
        level_3="Có báo cáo phân tích rủi ro khí hậu định lượng, kế hoạch ứng phó sự cố và bảo hiểm rủi ro môi trường."
    ),
    "E06": IndicatorDefinition(
        id="E06",
        pillar="E",
        name="Mục tiêu Môi trường và Đo lường Tiến độ (Environmental Targets & Progress)",
        description="Thiết lập các mục tiêu môi trường định lượng (Net Zero, giảm phát thải %) và theo dõi tiến độ thực hiện.",
        sources=["CSI 2025 - E4.1", "GRI 305-5", "Heliyon 2024 (ENV6)"],
        level_0="Không có mục tiêu môi trường.",
        level_1="Nêu mục tiêu chung chung mang tính khẩu hiệu không có mốc thời gian hay con số.",
        level_2="Thiết lập mục tiêu có mốc thời gian rõ ràng (ví dụ: giảm 15% phát thải đến năm 2030).",
        level_3="Báo cáo tiến độ đo lường thực tế đạt được so với mục tiêu cơ sở hàng năm."
    ),

    # -------------------------------------------------------------
    # PILLAR S: SOCIAL (S01 - S06)
    # -------------------------------------------------------------
    "S01": IndicatorDefinition(
        id="S01",
        pillar="S",
        name="Quy mô và Cơ cấu Lao động (Workforce Size & Composition)",
        description="Minh bạch tổng số lượng cán bộ công nhân viên và cơ cấu lao động theo hợp đồng, trình độ, độ tuổi.",
        sources=["CSI 2025 - S1.1", "GRI 2-7, GRI 401-1", "Heliyon 2024 (SOC1)"],
        level_0="Không công bố tổng số lượng lao động.",
        level_1="Mô tả định tính về đội ngũ nhân sự giàu kinh nghiệm.",
        level_2="Công bố chính xác tổng số lượng nhân viên tại ngày kết thúc năm tài chính.",
        level_3="Công bố chi tiết phân bổ lao động theo trình độ, độ tuổi, hợp đồng và tỷ lệ biến động nhân sự (turnover rate)."
    ),
    "S02": IndicatorDefinition(
        id="S02",
        pillar="S",
        name="Đa dạng và Bình đẳng Giới (Workforce Diversity & Equality)",
        description="Tỷ lệ lao động nữ trong toàn doanh nghiệp, vị trí quản lý và chính sách không phân biệt đối xử.",
        sources=["CSI 2025 - S1.2", "GRI 405-1", "Heliyon 2024 (SOC2)"],
        level_0="Không công bố số liệu nhân sự nữ.",
        level_1="Cam kết bình đẳng giới và cơ hội việc làm công bằng.",
        level_2="Công bố tỷ lệ lao động nữ cụ thể trong toàn công ty.",
        level_3="Công bố tỷ lệ phụ nữ trong ban lãnh đạo quản lý và chính sách thu hẹp khoảng cách lương theo giới."
    ),
    "S03": IndicatorDefinition(
        id="S03",
        pillar="S",
        name="Đào tạo và Phát triển Nguồn Nhân lực (Employee Training & Development)",
        description="Số giờ đào tạo bình quân, ngân sách đào tạo và các chương trình nâng cao năng lực cho nhân viên.",
        sources=["CSI 2025 - S2.1", "GRI 404-1, 404-2", "Heliyon 2024 (SOC3)"],
        level_0="Không công bố hoạt động đào tạo.",
        level_1="Mô tả các khóa học nội bộ và định hướng phát triển nhân tài.",
        level_2="Công bố chỉ số định lượng: số giờ đào tạo bình quân/người hoặc tổng ngân sách đào tạo.",
        level_3="Công bố ma trận đào tạo chi tiết theo cấp bậc nhân viên và đánh giá hiệu quả sau đào tạo."
    ),
    "S04": IndicatorDefinition(
        id="S04",
        pillar="S",
        name="An toàn và Sức khỏe Nghề nghiệp (Occupational Health & Safety)",
        description="Hệ thống quản lý an toàn lao động (ISO 45001), tỷ lệ tai nạn lao động và khám sức khỏe định kỳ.",
        sources=["CSI 2025 - S2.2", "GRI 403-1, 403-9", "Heliyon 2024 (SOC4)"],
        level_0="Không công bố thông tin an toàn lao động.",
        level_1="Cam kết bảo đảm môi trường làm việc an toàn, tổ chức khám sức khỏe.",
        level_2="Công bố áp dụng tiêu chuẩn an toàn hoặc số liệu tai nạn lao động (số ca tai nạn, số ngày nghỉ việc).",
        level_3="Đạt chứng nhận ISO 45001, 0 tai nạn lao động nghiêm trọng và có chương trình chăm sóc sức khỏe tâm thần."
    ),
    "S05": IndicatorDefinition(
        id="S05",
        pillar="S",
        name="Phúc lợi và Quan hệ Lao động (Employee Welfare & Labor Relations)",
        description="Chế độ bảo hiểm, lương thưởng, thỏa ước lao động tập thể và hoạt động công đoàn.",
        sources=["CSI 2025 - S3.1", "GRI 401-2, GRI 2-30", "Heliyon 2024 (SOC5)"],
        level_0="Không công bố thông tin chính sách phúc lợi.",
        level_1="Nêu chung chung về việc đóng BHXH đầy đủ và chăm lo đời sống nhân viên.",
        level_2="Công bố tỷ lệ ký kết thỏa ước lao động tập thể hoặc mức thu nhập bình quân của người lao động.",
        level_3="Chính sách phúc lợi vượt luật (bảo hiểm sức khỏe cao cấp, ESOP, hỗ trợ nhà ở) và khảo sát mức độ hài lòng."
    ),
    "S06": IndicatorDefinition(
        id="S06",
        pillar="S",
        name="Trách nhiệm với Khách hàng và Cộng đồng (Customer & Community Responsibility)",
        description="Bảo vệ quyền lợi người tiêu dùng, an toàn sản phẩm/dịch vụ và các chương trình tài trợ cộng đồng, từ thiện.",
        sources=["CSI 2025 - S4.1, S4.2", "GRI 413, GRI 418", "Heliyon 2024 (SOC6)"],
        level_0="Không công bố trách nhiệm khách hàng hay cộng đồng.",
        level_1="Tuyên bố định hướng vì cộng đồng và nâng cao chất lượng phục vụ khách hàng.",
        level_2="Công bố ngân sách đóng góp từ thiện/xã hội cụ thể hoặc chính sách bảo mật thông tin khách hàng.",
        level_3="Báo cáo đánh giá tác động xã hội của các dự án cộng đồng và tỷ lệ giải quyết khiếu nại khách hàng."
    ),

    # -------------------------------------------------------------
    # PILLAR G: GOVERNANCE (G01 - G06)
    # -------------------------------------------------------------
    "G01": IndicatorDefinition(
        id="G01",
        pillar="G",
        name="Cơ cấu và Tính Độc lập của HĐQT (Board Composition & Independence)",
        description="Quy mô HĐQT và tỷ lệ thành viên độc lập bảo đảm tính khách quan và cân bằng quyền lực.",
        sources=["ASEAN CG Scorecard - Part E", "CSI 2025 - G1.1", "Heliyon 2024 (GOV1)"],
        level_0="Không công bố danh sách hoặc quy mô HĐQT.",
        level_1="Liệt kê danh sách thành viên HĐQT nhưng không phân định rõ thành viên độc lập.",
        level_2="Công bố rõ ràng số lượng và tỷ lệ thành viên HĐQT độc lập.",
        level_3="Tỷ lệ thành viên độc lập đạt chuẩn tiên tiến (>= 1/3 theo luật chứng khoán hoặc >= 50% theo thông lệ ASEAN) kèm tiêu chuẩn đánh giá tính độc lập."
    ),
    "G02": IndicatorDefinition(
        id="G02",
        pillar="G",
        name="Tách bạch Vai trò Chủ tịch và CEO (Chairperson & CEO Separation)",
        description="Tách biệt chức danh Chủ tịch HĐQT và Tổng Giám đốc/Giám đốc điều hành theo Nghị định 155/2020/NĐ-CP.",
        sources=["ASEAN CG Scorecard - Part E.2", "Nghị định 155/2020/NĐ-CP", "Heliyon 2024 (GOV2)"],
        level_0="Không công bố chức danh Chủ tịch và Tổng Giám đốc.",
        level_1="Tuyên bố tuân thủ quy định quản trị nhưng không mô tả rõ ranh giới quyền hạn.",
        level_2="Xác nhận tách bạch hai vị trí: Chủ tịch HĐQT không kiêm nhiệm Tổng Giám đốc.",
        level_3="Quy định rõ ràng ranh giới phân công quyền hạn trong Điều lệ công ty và Quy chế nội bộ về quản trị công ty."
    ),
    "G03": IndicatorDefinition(
        id="G03",
        pillar="G",
        name="Đa dạng Giới trong Hội đồng Quản trị (Board Diversity)",
        description="Sự tham gia của thành viên nữ trong HĐQT và chính sách đa dạng hóa kỹ năng, giới tính lãnh đạo.",
        sources=["ASEAN CG Scorecard - Part E.1", "GRI 405-1", "Heliyon 2024 (GOV3)"],
        level_0="Không có thông tin giới tính của thành viên HĐQT.",
        level_1="Nêu chủ trương đa dạng hóa hội đồng quản trị.",
        level_2="Công bố có ít nhất 1 thành viên nữ trong HĐQT và nêu tỷ lệ nữ cụ thể.",
        level_3="Tỷ lệ thành viên nữ trong HĐQT >= 20-30% kèm chính sách đa dạng giới và chuyên môn được văn bản hóa."
    ),
    "G04": IndicatorDefinition(
        id="G04",
        pillar="G",
        name="Hoạt động và Giám sát của HĐQT (Board Activity & Oversight)",
        description="Số lượng phiên họp HĐQT trong năm, tỷ lệ tham dự họp và hoạt động của các ủy ban chuyên trách.",
        sources=["ASEAN CG Scorecard - Part D", "Luật Doanh nghiệp 2020", "Heliyon 2024 (GOV4)"],
        level_0="Không công bố số phiên họp HĐQT.",
        level_1="Báo cáo HĐQT đã tổ chức các cuộc họp định kỳ theo luật định.",
        level_2="Công bố chính xác số cuộc họp HĐQT (>= 4 phiên/năm) và tỷ lệ tham dự của từng thành viên.",
        level_3="Công bố hoạt động của các Ủy ban trực thuộc (Ủy ban Kiểm toán, Ủy ban Nhân sự, Ủy ban ESG/PTBV) kèm thù lao chi tiết."
    ),
    "G05": IndicatorDefinition(
        id="G05",
        pillar="G",
        name="Quản trị Rủi ro và Kiểm soát Nội bộ (Risk Management & Internal Controls)",
        description="Khung quản trị rủi ro toàn diện (COSO/ISO 31000), hệ thống kiểm toán nội bộ và giám sát rủi ro trọng yếu.",
        sources=["CSI 2025 - G2.1", "ASEAN CG Scorecard - Part D.2", "Heliyon 2024 (GOV5)"],
        level_0="Không công bố hệ thống kiểm soát nội bộ hay rủi ro.",
        level_1="Mô tả chung chung về ban kiểm soát và các phòng ban kiểm toán.",
        level_2="Công bố danh mục các rủi ro cốt lõi (tài chính, thị trường, vận hành, pháp lý) và biện pháp kiểm soát.",
        level_3="Áp dụng chuẩn mực quản trị rủi ro quốc tế (COSO/Basel II/III), có báo cáo độc lập của Ủy ban Kiểm toán."
    ),
    "G06": IndicatorDefinition(
        id="G06",
        pillar="G",
        name="Minh bạch, Đạo đức và Xung đột Lợi ích (Transparency, Ethics & Anti-Corruption)",
        description="Bộ quy tắc đạo đức kinh doanh, chính sách chống tham nhũng, giao dịch với các bên liên quan và tố giác sai phạm.",
        sources=["CSI 2025 - G3.1", "GRI 2-23, GRI 205", "Heliyon 2024 (GOV6)"],
        level_0="Không công bố quy tắc đạo đức hay chính sách chống tham nhũng.",
        level_1="Tuyên bố kinh doanh minh bạch và không chấp nhận hối lộ.",
        level_2="Ban hành Bộ quy tắc ứng xử, công bố danh mục giao dịch với người có liên quan (related party transactions).",
        level_3="Có kênh tố giác sai phạm độc lập (whistleblowing mechanism), đào tạo phòng chống tham nhũng 100% nhân sự và cam kết bảo vệ người tố giác."
    )
}
