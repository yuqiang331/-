import streamlit as st
import streamlit.components.v1 as components
import json

# 页面配置
st.set_page_config(
    page_title="中国水旱灾害可视化平台",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    section[data-testid="stSidebar"] {
        width: 280px !important;
    }
    
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    
    section[data-testid="stSidebar"] h3 {
        font-size: 1rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    section[data-testid="stSidebar"] h4 {
        font-size: 0.9rem !important;
        margin-bottom: 0.3rem !important;
    }
    
    .compact-metric {
        background: white;
        padding: 0.3rem;
        border-radius: 6px;
        border-left: 2px solid #e31a1c;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 0.3rem;
    }
    
    .compact-metric-label {
        font-size: 0.65rem;
        color: #666;
    }
    
    .compact-metric-value {
        font-size: 0.9rem;
        font-weight: 600;
        color: #e31a1c;
    }
    
    .compact-ranking-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.2rem 0;
        border-bottom: 1px dashed #f0f0f0;
        font-size: 0.8rem;
    }
    
    .compact-ranking-rank {
        color: #e31a1c;
        font-weight: 600;
        width: 1.5rem;
    }
    
    .compact-ranking-province {
        flex: 1;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    .compact-ranking-value {
        color: #e31a1c;
        font-weight: 600;
        margin-left: 0.5rem;
    }
    
    .element-container:has(iframe) {
        height: 750px;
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
    
    try:
        # 读取地图HTML模板
        with open('map_embed.html', 'r', encoding='utf-8') as f:
            files['html'] = f.read()
        
        # 读取GeoJSON
        with open('china_provinces.geojson', 'r', encoding='utf-8') as f:
            files['geojson'] = json.load(f)
        
        # 读取水旱灾害数据
        with open('flood_data.js', 'r', encoding='utf-8') as f:
            js_content = f.read()
            # 提取JSON数据 - 处理可能的多种格式
            if 'const floodData = ' in js_content:
                json_str = js_content.split('const floodData = ')[1].split(';')[0]
            elif 'var floodData = ' in js_content:
                json_str = js_content.split('var floodData = ')[1].split(';')[0]
            elif 'let floodData = ' in js_content:
                json_str = js_content.split('let floodData = ')[1].split(';')[0]
            else:
                # 如果都没有找到，尝试解析整个文件
                json_str = js_content
            
            files['flood_data'] = json.loads(json_str)
        
        return files
    except Exception as e:
        st.error(f"加载文件时出错: {e}")
        return None

# 加载文件
files = load_files()

if files is None:
    st.error("❌ 无法加载必要的数据文件")
    st.info("请确保以下文件都存在：\n- map_embed.html\n- china_provinces.geojson\n- flood_data.js")
else:
    data = files['flood_data']
    
    # ==================== 侧边栏：紧凑数据面板 ====================
    with st.sidebar:
        st.markdown("### 📊 数据面板")
        
        # 年份选择器
        years = data['metadata']['years']
        selected_year = st.selectbox(
            "📅 年份",
            options=years,
            index=0,
            format_func=lambda x: f"{x}年"
        )
        
        st.markdown("---")
        
        # 全国数据
        st.markdown("#### 📈 全国")
        national = data['national'][selected_year]
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="compact-metric">
                <div class="compact-metric-label">受灾人口</div>
                <div class="compact-metric-value">{national['population']:.0f}万</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="compact-metric">
                <div class="compact-metric-label">经济损失</div>
                <div class="compact-metric-value">{national['loss']:.1f}亿</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="compact-metric">
                <div class="compact-metric-label">死亡人口</div>
                <div class="compact-metric-value">{national['deaths']}人</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="compact-metric">
                <div class="compact-metric-label">受灾面积</div>
                <div class="compact-metric-value">{national['crop']:.0f}千公顷</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 当年TOP10排行榜
        st.markdown(f"#### 🏆 {selected_year} TOP10")
        provinces = data['provinces'][selected_year]
        top10 = sorted(provinces.items(), key=lambda x: x[1]['loss'], reverse=True)[:10]
        
        for i, (province, pdata) in enumerate(top10, 1):
            short_province = province if len(province) <= 6 else province[:4] + ".."
            cols = st.columns([1, 3, 2])
            with cols[0]:
                st.markdown(f"**{i}**")
            with cols[1]:
                st.markdown(f"<span title='{province}'>{short_province}</span>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(f"**{pdata['loss']:.1f}亿**")
        
        st.markdown("---")
        
        # 快捷对比
        with st.expander("🔍 快捷对比", expanded=False):
            other_years = [y for y in years if y != selected_year]
            if other_years:
                compare_year = st.selectbox(
                    "对比年份",
                    options=other_years,
                    index=0
                )
                
                if compare_year:
                    compare_data = data['national'][compare_year]
                    
                    loss_diff = compare_data['loss'] - national['loss']
                    loss_pct = (loss_diff / national['loss'] * 100) if national['loss'] > 0 else 0
                    
                    deaths_diff = compare_data['deaths'] - national['deaths']
                    deaths_pct = (deaths_diff / national['deaths'] * 100) if national['deaths'] > 0 else 0
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric(
                            f"损失{compare_year}",
                            f"{compare_data['loss']:.1f}亿",
                            delta=f"{loss_diff:+.1f}亿"
                        )
                    with col2:
                        st.metric(
                            f"死亡{compare_year}",
                            f"{compare_data['deaths']}人",
                            delta=f"{deaths_diff:+d}人"
                        )
        
        # 十年累计损失
        total_loss = sum(data['national'][y]['loss'] for y in data['metadata']['years'])
        st.markdown("---")
        st.markdown(f"""
        <div style="background: #f8f9fa; padding: 8px; border-radius: 8px; text-align: center;">
            <div style="font-size:0.7rem; color:#666;">十年累计损失</div>
            <div style="font-size:1.1rem; font-weight:600; color:#e31a1c;">{total_loss:.1f}亿元</div>
        </div>
        """, unsafe_allow_html=True)

    # ==================== 主区域：灾害地图 ====================
    st.markdown("### 🗺️ 灾害地图")
    st.caption("💡 点击省份查看详情 | 拖动时间轴浏览 | 使用搜索框定位")
    
    # 将数据嵌入HTML - 修复语法错误
    html_content = files['html']
    
    # 安全地嵌入GeoJSON数据
    geojson_str = json.dumps(files['geojson'], ensure_ascii=False)
    html_content = html_content.replace(
        'const embeddedGeoJSON = window.embeddedGeoJSON || null;',
        f'const embeddedGeoJSON = {geojson_str};'
    )
    
    # 安全地嵌入水旱灾害数据
    flood_data_str = json.dumps(data, ensure_ascii=False)
    html_content = html_content.replace(
        'const floodData = window.floodData || { provinces: {}, national: {}, metadata: { years: [] } };',
        f'const floodData = {flood_data_str};'
    )
    
    # 传递选中年份到地图
    html_content = html_content.replace(
        'let currentYear = \'2006\';',
        f'let currentYear = \'{selected_year}\';'
    )
    
    # 显示地图
    components.html(html_content, height=750)
    
    # ==================== 底部信息 ====================
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("📊 数据来源：《中国水旱灾害统计数据集》")
    with col2:
        st.caption(f"📅 当前显示：{selected_year}年")
    with col3:
        st.caption("🎯 点击地图省份查看详情")