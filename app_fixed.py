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

# 创建三列布局，比例调整为 1:2:1
col1, col2, col3 = st.columns([1.2, 2, 0.8])

# 加载文件
try:
    files = load_files()
    data = files['flood_data']
    
    # ==================== 左侧：数据预览 ====================
    with col1:
        st.markdown("### 📊 数据预览")
        
        # 年份选择器放在数据预览顶部
        years = data['metadata']['years']
        
        # 使用selectbox让用户选择年份
        selected_year = st.selectbox(
            "选择年份",
            options=years,
            index=0,  # 默认2006年
            key="year_selector"
        )
        
        st.markdown(f"#### {selected_year}年全国数据")
        
        # 获取选定年份的全国数据
        national = data['national'][selected_year]
        
        # 创建指标卡片
        col1_1, col1_2 = st.columns(2)
        with col1_1:
            st.metric("受灾人口", f"{national['population']:.1f}万", delta=None)
            st.metric("直接经济损失", f"{national['loss']:.1f}亿元", delta=None)
        with col1_2:
            st.metric("死亡人口", f"{national['deaths']}人", delta=None)
            st.metric("受灾面积", f"{national['crop']:.1f}千公顷", delta=None)
        
        # 显示当年TOP5省份
        st.markdown(f"#### 🏆 {selected_year}年TOP5省份")
        provinces = data['provinces'][selected_year]
        top5 = sorted(provinces.items(), key=lambda x: x[1]['loss'], reverse=True)[:5]
        
        for i, (province, pdata) in enumerate(top5, 1):
            # 使用容器让显示更美观
            with st.container():
                cols = st.columns([1, 4])
                with cols[0]:
                    st.markdown(f"**{i}**")
                with cols[1]:
                    st.markdown(f"**{province}**")
                    st.caption(f"损失: {pdata['loss']:.1f}亿 | 死亡: {pdata['deaths']}人")
        
        # 十年累计损失
        total_loss = sum(data['national'][y]['loss'] for y in data['metadata']['years'])
        st.markdown("---")
        st.metric("📈 十年累计损失", f"{total_loss:.1f}亿元")

    # ==================== 中间：灾害地图 ====================
    with col2:
        st.markdown("### 🗺️ 灾害地图")
        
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
        
        # 添加一个JavaScript监听器，让地图能够响应用户的点击
        # 这样当地图内部年份变化时，可以通知Streamlit
        html_content += f"""
        <script>
            // 创建一个函数来更新Streamlit的年份选择器
            function updateStreamlitYear(year) {{
                // 这里我们通过修改iframe的src来传递参数
                // 但实际Streamlit有更好的方式，这里简化处理
                console.log('地图年份变更为:', year);
            }}
            
            // 监听地图内部的年份变化
            document.addEventListener('yearChanged', function(e) {{
                updateStreamlitYear(e.detail.year);
            }});
        </script>
        """
        
        # 显示地图
        components.html(html_content, height=650)
        
        st.caption("💡 点击地图上的省份查看详情 | 拖动时间轴查看不同年份")

    # ==================== 右侧：数据说明 ====================
    with col3:
        st.markdown("### 📋 数据说明")
        
        with st.expander("📚 数据来源", expanded=True):
            st.info("""
            **《中国水旱灾害统计数据集》**
            
            - 时间范围：2006-2015年
            - 数据维度：31个省份
            - 更新频率：年度
            """)
        
        with st.expander("📊 指标说明", expanded=True):
            st.markdown("""
            **主要指标：**
            - **受灾人口**：因灾受影响人口
            - **死亡人口**：因灾死亡人数
            - **经济损失**：直接经济损失
            - **受灾面积**：农作物受灾面积
            
            **灾害等级：**
            - 🟥 特重：>50亿
            - 🟧 重度：10-50亿
            - 🟨 中度：1-10亿
            - 🟩 轻度：<1亿
            """)
        
        with st.expander("🎯 功能说明", expanded=True):
            st.markdown("""
            **操作指南：**
            1. 选择年份查看数据
            2. 点击地图省份看详情
            3. 拖动时间轴播放动画
            4. 搜索框快速定位
            5. 切换日夜主题
            
            **特色功能：**
            - 实时数据联动
            - 灾情排行榜
            - 趋势图表
            """)
        
        # 添加一些快捷链接
        st.markdown("---")
        st.markdown("#### 🔗 快捷链接")
        
        # 创建一个简单的年份快速切换
        quick_years = st.multiselect(
            "快速对比年份",
            options=years,
            default=["2006", "2010", "2015"],
            max_selections=3
        )
        
        if quick_years:
            st.markdown("**对比数据：**")
            for y in quick_years:
                if y != selected_year:
                    d = data['national'][y]
                    st.caption(f"{y}: 损失{d['loss']:.1f}亿 | 死亡{d['deaths']}人")

except Exception as e:
    st.error(f"❌ 加载失败: {e}")
    st.exception(e)
    st.info("请确保以下文件都存在：\n- map_embed.html\n- china_provinces.geojson\n- flood_data.js")

# 底部
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 10px;'>
        <p>毕业设计 · 中国水旱灾害可视化分析与设计</p>
        <p style='font-size: 0.8rem;'>数据来源：《中国水旱灾害统计数据集》(2006-2015)</p>
    </div>
    """,
    unsafe_allow_html=True
)