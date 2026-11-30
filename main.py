import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans
import glob

# 페이지 설정
st.set_page_config(
    page_title="K콘텐츠 간행물 분석 대시보드",
    page_icon="📊",
    layout="wide"
)

st.title("📚 K콘텐츠 간행물 서브제목 분석 대시보드")
st.markdown("서브제목 길이별 회귀 분석 및 상관계수, 그리고 서브 카테고리별 군집(Clustering) 분석을 제공합니다.")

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
df_pub_sub = df_pub.dropna(subset=['서브제목']).copy()
df_pub_sub['서브제목_길이'] = df_pub_sub['서브제목'].astype(str).apply(len)
df_pub_sub['조회수_정제'] = df_pub_sub['서브조회수'].fillna(df_pub_sub['조회수'])

# 주요 지표 요약
col1, col2, col3 = st.columns(3)
col1.metric("서브제목 있는 간행물 수", f"{len(df_pub_sub):,}개")
col2.metric("평균 서브제목 길이", f"{df_pub_sub['서브제목_길이'].mean():.1f}자")
col3.metric("평균 조회수", f"{df_pub_sub['조회수_정제'].mean():,.1f}회")

st.divider()

# 1. 첫 번째 행: 서브제목 길이별 회귀 분석 그래프 + 상관계수 표시 (나란히 배치)
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")

col_left, col_right = st.columns([2, 1])

with col_left:
    st.markdown("**[산점도 및 회귀선]** 마우스를 올리면 상세 정보가 표시됩니다.")
    fig1 = px.scatter(
        df_pub_sub,
        x='서브제목_길이',
        y='조회수_정제',
        hover_data=['서브제목', '서브등록일', '조회수_정제'],
        labels={'서브제목_길이': '서브제목 길이 (글자수)', '조회수_정제': '조회수'},
        title="서브제목 길이별 조회수 OLS 회귀선",
        trendline="ols"
    )
    fig1.update_traces(marker=dict(size=8, color='purple'))
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    st.markdown("**[상관계수 지표]**")
    # 상관계수 계산
    corr_val = df_pub_sub['서브제목_길이'].corr(df_pub_sub['조회수_정제'])
    st.metric("제목 길이와 조회수 상관계수 (r)", f"{corr_val:.4f}")
    
    if abs(corr_val) < 0.2:
        st.info("💡 상관계수가 0에 가까워 제목 길이와 조회수 간의 선형 관계가 뚜렷하지 않습니다.")
    elif corr_val > 0:
        st.success("💡 양의 상관관계: 제목이 길어질수록 조회수가 다소 증가하는 경향이 있습니다.")
    else:
        st.warning("💡 음의 상관관계: 제목이 짧을수록 조회수가 다소 증가하는 경향이 있습니다.")

st.divider()

# 2. 두 번째 행: 군집(Clustering) 분석 그래프
st.subheader("🔍 서브 카테고리별 K-Means 군집(Clustering) 분석")
st.markdown("선택한 카테고리 내에서 데이터(제목 길이, 조회수 등)를 기준으로 알고리즘이 자동으로 **유사한 성향의 그룹(군집)**으로 분류합니다.")

# 데이터 내 '서브카테고리' 또는 유사한 컬럼 탐색
category_col = None
for col in df_pub_sub.columns:
    if '카테고리' in col or '분류' in col or '유형' in col:
        category_col = col
        break

if category_col:
    categories = df_pub_sub[category_col].dropna().unique()
    selected_category = st.selectbox("분석할 서브 카테고리를 선택하세요", options=categories)
    
    # 선택한 카테고리 데이터 필터링
    df_cat = df_pub_sub[df_pub_sub[category_col] == selected_category].copy()
    st.info(f"📌 **'{selected_category}'** 카테고리에 속하는 간행물은 총 **{len(df_cat)}개**입니다.")
    
    if len(df_cat) >= 3:
        # 군집 분석을 위한 특성 데이터 준비 (제목 길이, 조회수 정규화 및 활용)
        X_cluster = df_cat[['서브제목_길이', '조회수_정제']].copy()
        
        # 데이터가 너무 적을 경우를 대비해 군집 개수(n_clusters) 동적 조절 (기본 3개 또는 데이터 수 기준)
        n_clusters = min(3, len(df_cat))
        
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        df_cat['군집'] = kmeans.fit_predict(X_cluster)
        df_cat['군집'] = df_cat['군집'].astype(str) # 색상 구분을 위해 문자열 변환
        
        # 군집 결과 산점도 시각화
        fig_cluster = px.scatter(
            df_cat,
            x='서브제목_길이',
            y='조회수_정제',
            color='군집',
            hover_data=['서브제목', '서브등록일', '조회수_정제'],
            labels={'서브제목_길이': '서브제목 길이 (글자수)', '조회수_정제': '조회수', '군집': '자동 분류 군집'},
            title=f"'{selected_category}' 카테고리 내 데이터 군집(Clustering) 분포"
        )
        fig_cluster.update_traces(marker=dict(size=10))
        st.plotly_chart(fig_cluster, use_container_width=True)
        
        st.info("💡 **군집 분석 해석:** 데이터의 '제목 길이'와 '조회수' 패턴이 비슷한 게시물끼리 AI가 자동으로 그룹(0, 1, 2...)으로 묶어 분포를 보여줍니다.")
    else:
        st.warning("군집 분석을 수행하기에 데이터 개수가 너무 부족합니다 (최소 3개 이상 필요).")
else:
    st.error("❌ 데이터 파일 안에 '카테고리' 또는 '분류'와 관련된 열(Column)이 존재하지 않습니다.")
