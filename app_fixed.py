import streamlit as st
import streamlit.components.v1 as components
import json

# 页面配置
st.set_page_config(
    page_title="中国水旱灾害可视化平台",
    page_icon="🌊",
    layout="wide"
)

# 自定义CSS，让地图占据更大空间
st.markdown("""
<style>
    /* 让地图容器占据更大空间 */
    .stApp {
        background: #f5f5f5;
    }
    
    /* 调整板块间距 */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100% !important;
    }
    
    /* 让地图容器有固定高度 */
    .element-container:has(iframe) {
        height: 750px;
    }
    
    /* 让侧边栏稍微窄一点 */
    section[data-testid="stSidebar"] {
        width: 300px !important;
    }
    
    /* 美化指标卡片 */
    div[data-testid="stMetric"] {
        background: white;
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border-left: 3px solid #e31a1c;
    }
    
    /* 美化排行榜 */
    .ranking-item {
        background: white;
        padding: 8px 12px;
        margin: 5px 0;
        border-radius: 8px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        display: flex;
        align-items: center;
        transition: all 0.2s;
    }
    
    .ranking-item:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
    }
    
    .ranking-rank {
        background: #e31a1c;
        color: white;
        width: 24px;
        height: 24px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        font-weight: bold;
        margin-right: 10px;
    }
    
    .ranking-province {
        flex: 1;
        font-weight: 500;
    }
    
    .ranking-value {
        color: #e31a1c;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# 标题
st.title("🌊 中国水旱灾害可视化平台")
st.caption("2006-2015年 · 中国水旱灾害统计数据集")
st.markdown("---")

# 读取所有文件
@st.cache_data
def load_files():
    """加载所有数据文件"""
    files = {}
    
    # 读取地图HTML模板
    with open('map_embed.html', 'r', encoding='utf-8') as f:
        files['html'] = f.read()
    
    # 读取GeoJSON
    with open('china_provinces.geojson', 'r', encoding='utf-8') as f:
        files['geojson'] = json.load(f)
    
    # 读取水旱灾害数据
    with open('flood_data.js', 'r', encoding='utf-8') as f:
        js_content = f.read()
        # 提取JSON数据
        json_str = js_content.split('const floodData = ')[1].split(';')[0]
        files['flood_data'] = json.loads(json_str)
    
    return files

# 加载文件
try:
    files = load_files()
    data = files['flood_data']
    
    # ==================== 侧边栏：数据预览和控制 ====================
    with st.sidebar:
        st.markdown("### 📊 数据控制面板")
        
        # 年份选择器
        years = data['metadata']['years']
        selected_year = st.selectbox(
            "📅 选择年份",
            options=years,
            index=0,
            format_func=lambda x: f"{x}年"
        )
        
        st.markdown("---")
        
        # 全国数据卡片
        st.markdown("#### 📈 全国概况")
        national = data['national'][selected_year]
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("受灾人口", f"{national['population']:.1f}万")
            st.metric("经济损失", f"{national['loss']:.1f}亿")
        with col2:
            st.metric("死亡人口", f"{national['deaths']}人")
            st.metric("受灾面积", f"{national['crop']:.1f}千公顷")
        
        st.markdown("---")
        
        # 当年TOP10排行榜
        st.markdown(f"#### 🏆 {selected_year}年TOP10")
        provinces = data['provinces'][selected_year]
        top10 = sorted(provinces.items(), key=lambda x: x[1]['loss'], reverse=True)[:10]
        
        for i, (province, pdata) in enumerate(top10, 1):
            # 简化显示，只显示省份和损失
            cols = st.columns([1, 3, 2])
            with cols[0]:
                st.markdown(f"**{i}**")
            with cols[1]:
                st.markdown(province)
            with cols[2]:
                st.markdown(f"**{pdata['loss']:.1f}亿**")
        
        st.markdown("---")
        
        # 快捷对比
        st.markdown("#### 🔍 快捷对比")
        compare_year = st.selectbox(
            "对比年份",
            options=[y for y in years if y != selected_year],
            index=0 if len(years) > 1 else None,
            key="compare"
        )
        
        if compare_year:
            compare_data = data['national'][compare_year]
            col1, col2 = st.columns(2)
            with col1:
                delta_loss = compare_data['loss'] - national['loss']
                st.metric(
                    "损失对比",
                    f"{compare_data['loss']:.1f}亿",
                    delta=f"{delta_loss:+.1f}亿"
                )
            with col2:
                delta_deaths = compare_data['deaths'] - national['deaths']
                st.metric(
                    "死亡对比",
                    f"{compare_data['deaths']}人",
                    delta=f"{delta_deaths:+d}人"
                )

    # ==================== 主区域：灾害地图 ====================
    st.markdown("### 🗺️ 灾害地图")
    st.caption("💡 点击省份查看详情 | 拖动时间轴浏览 | 使用搜索框定位")
    
    # 将数据嵌入HTML
    html_content = files['html']
    
    # 嵌入GeoJSON数据
    html_content = html_content.replace(
        'const embeddedGeoJSON = window.embeddedGeoJSON || null;',
        f'const embeddedGeoJSON = {json.dumps(files["geojson"])};'
    )
    
    # 嵌入水旱灾害数据
    html_content = html_content.replace(
        'const floodData = window.floodData || { provinces: {}, national: {}, metadata: { years: [] } };',
        f'const floodData = {json.dumps(files["flood_data"])};'
    )
    
    # 传递选中年份到地图
    html_content = html_content.replace(
        'let currentYear = \'2006\';',
        f'let currentYear = \'{selected_year}\';'
    )
    
    # 显示地图 - 设置更高的高度
    components.html(html_content, height=750)
    
    # ==================== 底部：额外信息 ====================
    st.markdown("---")
    
    # 创建三列显示底部信息
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 📊 数据来源")
        st.info("《中国水旱灾害统计数据集》(2006-2015)")
    
    with col2:
        st.markdown("#### 🎯 功能列表")
        st.success("""
        • 年份滑动浏览
        • 省份点击详情
        • 灾情排行榜
        • 数据对比分析
        """)
    
    with col3:
        st.markdown("#### 📝 使用说明")
        st.warning("""
        1. 左侧面板选择年份
        2. 点击地图查看省份
        3. 拖动时间轴播放
        4. 使用搜索框定位
        """)

except Exception as e:
    st.error(f"❌ 加载失败: {e}")
    st.exception(e)
    st.info("请确保以下文件都存在：\n- map_embed.html\n- china_provinces.geojson\n- flood_data.js")