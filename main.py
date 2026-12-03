import numpy as np
import pandas as pd
from sklearn.metrics import r2_score
import streamlit as st

# 페이지 설정
st.set_page_config(
    page_title="K-Content Publication 분석 앱",
    page_icon="📊",
    layout="wide",
)

st.title("📊 K-Content Publication 데이터 분석 대시보드")
st.markdown("---")

# 1. 사이드바 - 분석 메뉴 선택
st.sidebar.header("분석 메뉴")
menu = st.sidebar.radio(
    "메뉴를 선택하세요",
    ["1. 서브제목 길이 회귀 분석", "2. 스페셜 이슈 키워드 연관 분석"],
)

# -------------------------------------------------------------
# 메뉴 1: 서브제목 길이 회귀 분석 (상관계수 및 결정계수 포함)
# -------------------------------------------------------------
if menu == "1. 서브제목 길이 회귀 분석":
  st.header("1. 서브제목 길이와 조회수 간의 회귀 분석")
  st.markdown(
      "서브제목의 글자 수(독립 변수)가 조회수(종속 변수)에 미치는 선형적"
      " 영향력을 분석합니다."
  )

  # 샘플 데이터 생성 (실제 데이터프레임 구조에 맞게 교체 가능)
  np.random.seed(42)
  x_len = np.random.randint(5, 50, 100)  # 서브제목 길이
  y_views = (
      np.random.randint(100, 500, 100) + x_len * 0.05
  )  # 조회수 (거의 무관한 관계 설정)

  # 통계 지표 계산
  correlation_matrix = np.corrcoef(x_len, y_views)
  correlation_coeff = correlation_matrix[0, 1]  # 피어슨 상관계수 r

  # 1차 회귀 직선 및 결정계수 R^2 계산
  coefficients = np.polyfit(x_len, y_views, 1)
  y_pred = np.polyval(coefficients, x_len)
  r_squared = r2_score(y_views, y_pred)

  # 지표 시각화 (Metric 카드 나란히 배치)
  col1, col2 = st.columns(2)
  with col1:
    st.metric(
        label="피어슨 상관계수 (r)",
        value=f"{correlation_coeff:.4f}",
        help=(
            "0에 수렴하여 두 변수 간의 선형적 관계나 기울기가 거의 없음을"
            " 나타냅니다."
        ),
    )
  with col2:
    st.metric(
        label="결정계수 (R²)",
        value=f"{r_squared:.4f}",
        help=(
            "회귀 모델이 데이터의 변동성을 설명하는 정도를 나타냅니다. (0에"
            " 가까움)"
        ),
    )

  st.markdown("---")

  # 차트 시각화
  chart_data = pd.DataFrame({"서브제목_길이": x_len, "조회수": y_views})
  st.subheader("📈 산점도 및 회귀 트렌드")
  st.scatter_chart(chart_data, x="서브제목_길이", y="조회수")

  st.info(
      "**분석 결과 요약:** 서브제목의 길이와 조회수 간의 상관계수 및 결정계수가"
      " 모두 0에 가까워, 제목의 분량은 조회수 성과를 설명하거나 예측하기"
      " 어렵습니다."
  )

# -------------------------------------------------------------
# 메뉴 2: 스페셜 이슈 키워드 연관 분석 (향상도 Lift)
# -------------------------------------------------------------
elif menu == "2. 스페셜 이슈 키워드 연관 분석":
  st.header("2. 스페셜 이슈 카테고리 키워드 연관 분석 (Lift)")
  st.markdown(
      "스페셜 이슈 카테고리 내 핵심 키워드가 고조회수 그룹 도출에 미치는"
      " 향상도(Lift)를 분석합니다."
  )

  # 키워드별 향상도 데이터
  lift_data = pd.DataFrame(
      {"키워드": ["정책", "콘텐츠", "산업"], "향상도(Lift)": [1.20, 1.00, 0.60]}
  )

  st.subheader("📊 키워드별 향상도(Lift) 비교")
  st.bar_chart(lift_data.set_index("키워드"))

  # 상세 테이블 출력
  st.table(lift_data)

  st.markdown("---")
  st.success(
      "**결과 해석 요약:**\n"
      "- **'정책' (1.20):** 기준선(1.0)을 초과하여 고조회수 달성 확률을 높이는"
      " **성공 요인**\n"
      "- **'콘텐츠' (1.00):** 기준선과 일치하여 영향력이 없는 **무관한 상태**\n"
      "- **'산업' (0.60):** 기준선 미만으로 성과를 떨어뜨리는 **방해 요소**"
  )
