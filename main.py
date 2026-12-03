import numpy as np
import pandas as pd
from sklearn.metrics import r2_score
import streamlit as st

# [기존 화면 구성 및 데이터 로드 부분은 그대로 유지]
st.title("📊 K-Content Publication 데이터 분석 대시보드")

# 예시 데이터 (작성 중이신 원본 데이터프레임이나 변수로 대체하여 사용하세요)
np.random.seed(42)
x_len = np.random.randint(5, 50, 100)  # 서브제목 길이
y_views = np.random.randint(100, 500, 100) + x_len * 0.05  # 조회수

st.header("1. 서브제목 길이와 조회수 간의 회귀 분석")

# 1. 상관계수(r) 및 결정계수(R^2) 계산 로직
correlation_matrix = np.corrcoef(x_len, y_views)
correlation_coeff = correlation_matrix[0, 1]  # 피어슨 상관계수 r

# 1차 회귀 직선 및 결정계수 R^2 계산
coefficients = np.polyfit(x_len, y_views, 1)
y_pred = np.polyval(coefficients, x_len)
r_squared = r2_score(y_views, y_pred)

# 2. 상관계수 지표 옆에 결정계수 지표를 나란히 출력하는 부분
col1, col2 = st.columns(2)

with col1:
  st.metric(
      label="피어슨 상관계수 (r)",
      value=f"{correlation_coeff:.4f}",
      help="두 변수 간의 선형 상관 정도를 나타냅니다.",
  )

with col2:
  st.metric(
      label="결정계수 (R²)",
      value=f"{r_squared:.4f}",
      help="회귀 모델이 데이터의 변동성을 설명하는 정도를 나타냅니다.",
  )

# 3. 기존 그래프 및 시각화 부분 유지
chart_data = pd.DataFrame({"서브제목_길이": x_len, "조회수": y_views})
st.subheader("📈 산점도 및 회귀 트렌드")
st.scatter_chart(chart_data, x="서브제목_길이", y="조회수")
