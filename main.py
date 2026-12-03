import glob
import numpy as np
import pandas as pd
import plotly.express as px
from sklearn.metrics import r2_score
import streamlit as st

# 페이지 설정
st.set_page_config(
    page_title="K콘텐츠 서브 카테고리 연관 분석 대시보드", page_icon="📊", layout="wide"
)

st.title("📚 K콘텐츠 서브제목 및 연관 분석 대시보드")
st.markdown(
    "서브제목 길이별 회귀 분석 및 상관계수와, 서브 카테고리별 키워드 연관"
    " 분석(고조회수 연관성)을 제공합니다."
)


# 데이터 로드 함수 (폴더 안의 CSV 파일 자동 탐색)
@st.cache_data
def load_data():
  csv_files = glob.glob("*.csv")
  if not csv_files:
    raise FileNotFoundError("폴더에 CSV 파일이 존재하지 않습니다.")

  target_file = csv_files[0]

  try:
    df_pub = pd.read_csv(target_file, encoding="utf-8")
  except:
    df_pub = pd.read_csv(target_file, encoding="cp949")

  return df_pub, target_file


# 데이터 불러오기 실행
try:
  df_pub, loaded_file_name = load_data()
except Exception as e:
  st.error(f"❌ 파일을 불러오는 중 오류가 발생했습니다. (오류내용: {e})")
  st.stop()

# 서브제목 데이터 정제
df_pub_sub = df_pub.dropna(subset=["서브제목"]).copy()
df_pub_sub["서브제목_길이"] = df_pub_sub["서브제목"].astype(str).apply(len)
df_pub_sub["조회수_정제"] = df_pub_sub["서브조회수"].fillna(
    df_pub_sub["조회수"]
)

# 주요 지표 요약
col1, col2, col3 = st.columns(3)
col1.metric("서브제목 있는 간행물 수", f"{len(df_pub_sub):,}개")
col2.metric("평균 서브제목 길이", f"{df_pub_sub['서브제목_길이'].mean():.1f}자")
col3.metric("평균 조회수", f"{df_pub_sub['조회수_정제'].mean():,.1f}회")

st.divider()

# 1. 첫 번째 행: 서브제목 길이별 회귀 분석 그래프 + 상관계수/결정계수 지표 표시 (나란히 배치)
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관/결정계수")

col_left, col_right = st.columns([2, 1])

with col_left:
  st.markdown(
      "**[산점도 및 회귀선]** 마우스를 올리면 상세 정보가 표시됩니다."
  )
  fig1 = px.scatter(
      df_pub_sub,
      x="서브제목_길이",
      y="조회수_정제",
      hover_data=["서브제목", "서브등록일", "조회수_정제"],
      labels={"서브제목_길이": "서브제목 길이 (글자수)", "조회수_정제": "조회수"},
      title="서브제목 길이별 조회수 OLS 회귀선",
      trendline="ols",
  )
  fig1.update_traces(marker=dict(size=8, color="purple"))
  st.plotly_chart(fig1, use_container_width=True)

with col_right:
  st.markdown("**[통계 지표]**")

  # 1. 상관계수 및 결정계수(R^2) 계산 로직 추가
  x_vals = df_pub_sub["서브제목_길이"]
  y_vals = df_pub_sub["조회수_정제"]

  corr_val = x_vals.corr(y_vals)

  # OLS 회귀 예측값 계산을 위한 다항식 피팅(1차) 및 R2 계산
  coeffs = np.polyfit(x_vals, y_vals, 1)
  y_pred = np.polyval(coeffs, x_vals)
  r2_val = r2_score(y_vals, y_pred)

  # 2. 상관계수(r)와 결정계수(R²)를 나란히 배치하기 위해 내부 컬럼 사용
  sub_col1, sub_col2 = st.columns(2)
  with sub_col1:
    st.metric(
        label="상관계수 (r)",
        value=f"{corr_val:.4f}",
        help="두 변수 간의 선형 상관 정도를 나타냅니다.",
    )
  with sub_col2:
    st.metric(
        label="결정계수 (R²)",
        value=f"{r2_val:.4f}",
        help=(
            "회귀 모델이 데이터의 변동성을 설명하는 정도를 나타냅니다."
        ),
    )

  # 설명 문구 출력
  if abs(corr_val) < 0.2:
    st.info(
        "💡 상관계수가 0에 가까워 제목 길이와 조회수 간의 선형 관계가"
        " 뚜렷하지 않습니다."
    )
  elif corr_val > 0:
    st.success(
        "💡 양의 상관관계: 제목이 길어질수록 조회수가 다소 증가하는 경향이"
        " 있습니다."
    )
  else:
    st.warning(
        "💡 음의 상관관계: 제목이 짧을수록 조회수가 다소 증가하는 경향이"
        " 있습니다."
    )

st.divider()

# 2. 두 번째 행: 연관 분석 (Association Analysis) - 키워드와 고조회수의 연관성
st.subheader("🔍 서브 카테고리별 키워드 연관 분석 (고조회수 연관성)")
st.markdown(
    "서브 카테고리를 선택한 후, **'콘텐츠'**, **'주도'**, **'동향'** 등 주요"
    " 키워드가 포함될 때 **상위 조회수(고조회수) 그룹에 속할 연관성(향상도,"
    " Lift)**을 분석합니다."
)

# 데이터 내 '서브카테고리' 또는 유사한 컬럼 탐색
category_col = None
for col in df_pub_sub.columns:
  if "카테고리" in col or "분류" in col or "유형" in col:
    category_col = col
    break

if category_col:
  categories = df_pub_sub[category_col].dropna().unique()
  selected_category = st.selectbox(
      "분석할 서브 카테고리를 선택하세요", options=categories
  )

  # 선택한 카테고리 데이터 필터링
  df_cat = df_pub_sub[df_pub_sub[category_col] == selected_category].copy()
  st.info(
      f"📌 **'{selected_category}'** 카테고리에 속하는 간행물은 총"
      f" **{len(df_cat)}개**입니다."
  )

  if len(df_cat) >= 5:
    # 고조회수 기준 정의 (선택한 카테고리 내 조회수 중앙값 이상)
    median_views = df_cat["조회수_정제"].median()
    df_cat["고조회수여부"] = (df_cat["조회수_정제"] >= median_views).astype(
        int
    )

    target_keywords = [
        "콘텐츠",
        "주도",
        "동향",
        "시장",
        "글로벌",
        "산업",
        "정책",
        "통계",
    ]
    association_results = []

    total_docs = len(df_cat)
    total_high_views = df_cat["고조회수여부"].sum()
    p_high = total_high_views / total_docs if total_docs > 0 else 0

    for kw in target_keywords:
      has_kw = df_cat["서브제목"].astype(str).str.contains(kw)
      kw_count = has_kw.sum()

      if kw_count > 0:
        p_a = kw_count / total_docs
        p_a_and_b = (
            (has_kw) & (df_cat["고조회수여부"] == 1)
        ).sum() / total_docs
        confidence = p_a_and_b / p_a if p_a > 0 else 0
        lift = confidence / p_high if p_high > 0 else 0

        association_results.append({
            "키워드": kw,
            "포함건수": kw_count,
            "신뢰도": confidence,
            "향상도": lift,
        })

    if association_results:
      df_assoc = pd.DataFrame(association_results)
      df_assoc = df_assoc.sort_values(by="향상도", ascending=False)

      fig_assoc = px.bar(
          df_assoc,
          x="키워드",
          y="향상도",
          text_auto=".2f",
          color="향상도",
          color_continuous_scale="Sunset",
          labels={"향상도": "연관 분석 향상도 (Lift)", "키워드": "키워드"},
          title=(
              f"'{selected_category}' 카테고리 키워드별 고조회수 연관성 (향상도)"
          ),
      )
      fig_assoc.add_hline(
          y=1.0, line_dash="dash", line_color="gray", annotation_text="기준선 (Lift = 1.0)"
      )
      fig_assoc.update_traces(
          textfont_size=12, textangle=0, textposition="outside", cliponaxis=False
      )
      st.plotly_chart(fig_assoc, use_container_width=True)

      st.markdown(
          """
            💡 **연관 분석(Lift) 해석 가이드:**
            * **향상도(Lift) > 1.0**: 해당 키워드가 포함될 경우, 평균에 비해 **고조회수 달성 확률이 높음 (긍정적 연관성)**을 의미합니다.
            * **향상도(Lift) = 1.0**: 키워드와 조회수 간에 연관성이 없음을 의미합니다.
            """
      )

      with st.expander("📋 연관 분석 상세 통계 보기"):
        st.dataframe(
            df_assoc[["키워드", "포함건수", "신뢰도", "향상도"]],
            use_container_width=True,
        )
    else:
      st.warning(
          "선택한 카테고리 내에 지정된 핵심 키워드가 포함된 서브제목이 없습니다."
      )
  else:
    st.warning(
        "연관 분석을 수행하기에 데이터 개수가 너무 부족합니다 (최소 5개 이상"
        " 필요)."
    )
else:
  st.error(
      "❌ 데이터 파일 안에 '카테고리' 또는 '분류'와 관련된 열(Column)이 존재하지"
      " 않습니다."
  )
