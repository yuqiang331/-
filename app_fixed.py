import streamlit as st
import streamlit.components.v1 as components
import json

# 页面配置
st.set_page_config(
    page_title="中国水旱灾害可视化平台",
    page_icon="🌊",
    layout="wide"
)

# 标题
st.title("🌊 中国水旱灾害可视化平台 (2006-2015)")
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

# 创建两列布局
col1, col2 = st.columns([1, 3])

with col1:
    st.markdown("### 📊 数据说明")
    st.info("""
    **数据来源**：《中国水旱灾害统计数据集》
    
    **时间范围**：2006年-2015年
    
    **主要指标**：
    - 受灾人口
    - 死亡人口
    - 直接经济损失
    - 受灾面积
    """)
    
    # 显示2006年数据预览
    st.markdown("### 📈 2006年数据预览")
    try:
        files = load_files()
        data = files['flood_data']
        national = data['national']['2006']
        
        st.metric("受灾人口", f"{national['population']:.1f}万")
        st.metric("死亡人口", f"{national['deaths']}人")
        st.metric("经济损失", f"{national['loss']:.1f}亿元")
        st.metric("受灾面积", f"{national['crop']:.1f}千公顷")
    except:
        st.warning("等待数据加载...")

with col2:
    st.markdown("### 🗺️ 灾害地图")
    
    try:
        # 加载文件
        files = load_files()
        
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
        
        # 显示地图
        components.html(html_content, height=700)
        
        st.success("✅ 地图加载成功！点击省份查看详情")
        
    except Exception as e:
        st.error(f"❌ 加载失败: {e}")
        st.info("请确保以下文件都存在：\n- map_embed.html\n- china_provinces.geojson\n- flood_data.js")

# 底部
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:gray;'>毕业设计 · 中国水旱灾害可视化分析与设计</div>",
    unsafe_allow_html=True
)