import streamlit as st
import streamlit.components.v1 as components
import os
import json
import base64

# 页面配置
st.set_page_config(
    page_title="中国水旱灾害可视化平台",
    page_icon="🌊",
    layout="wide"
)

# 标题
st.title("🌊 中国水旱灾害可视化平台 (2006-2015)")
st.markdown("---")

def load_file_content(file_path):
    """加载文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        st.error(f"无法加载 {file_path}: {e}")
        return None

def embed_file_in_html(html_content, file_path, placeholder):
    """将文件内容嵌入HTML"""
    file_content = load_file_content(file_path)
    if file_content:
        # 使用Base64编码嵌入
        encoded = base64.b64encode(file_content.encode('utf-8')).decode('utf-8')
        # 创建数据URL
        data_url = f"data:application/json;base64,{encoded}"
        return html_content.replace(placeholder, f'"{data_url}"')
    return html_content

# 创建两列布局
col1, col2 = st.columns([1, 4])

with col1:
    st.markdown("### 📊 数据说明")
    st.info(
        """
        **数据来源**：《中国水旱灾害统计数据集》
        
        **时间范围**：2006年-2015年
        
        **主要指标**：
        - 受灾人口
        - 死亡人口
        - 直接经济损失
        - 受灾面积
        
        **功能说明**：
        - 🗺️ 点击地图查看各省详情
        - ⏰ 时间轴查看年度变化
        - 📈 排行榜显示TOP10
        - 📊 图表展示经济损失
        """
    )
    
    # 文件状态检查
    st.markdown("### 📁 文件状态")
    files = ['index.html', 'flood_data.js', 'china_provinces.geojson']
    for file in files:
        if os.path.exists(file):
            st.success(f"✅ {file}")
        else:
            st.error(f"❌ {file}")

with col2:
    # 检查所有文件是否存在
    all_files_exist = all(os.path.exists(f) for f in files)
    
    if all_files_exist:
        try:
            # 读取HTML模板
            with open('index.html', 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # 读取数据文件
            with open('flood_data.js', 'r', encoding='utf-8') as f:
                js_content = f.read()
            
            # 读取GeoJSON文件
            with open('china_provinces.geojson', 'r', encoding='utf-8') as f:
                geojson_content = f.read()
            
            # 创建一个新的HTML字符串，将GeoJSON直接嵌入为JavaScript变量
            embedded_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                <script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
                <script>
                    // 嵌入GeoJSON数据
                    const embeddedGeoJSON = {geojson_content};
                    
                    // 嵌入水旱灾害数据
                    {js_content.replace('const floodData =', 'const floodData =')}
                </script>
            </head>
            <body>
                {html_content.split('<body>')[1].split('</body>')[0]}
                <script>
                    // 修改fetch请求，使用嵌入的数据
                    const originalFetch = window.fetch;
                    window.fetch = function(url, options) {{
                        if (url === 'china_provinces.geojson') {{
                            return Promise.resolve(new Response(
                                JSON.stringify(embeddedGeoJSON),
                                {{
                                    status: 200,
                                    headers: {{ 'Content-Type': 'application/json' }}
                                }}
                            ));
                        }}
                        return originalFetch(url, options);
                    }};
                    
                    // 确保floodData可用
                    if (typeof floodData === 'undefined') {{
                        console.error('floodData未定义');
                    }}
                </script>
            </body>
            </html>
            """
            
            st.markdown("### 🗺️ 灾害地图")
            components.html(embedded_html, height=700, scrolling=False)
            
        except Exception as e:
            st.error(f"❌ 加载失败: {e}")
            st.exception(e)
    else:
        st.warning("请确保所有必要文件都在当前目录下")

# 文件上传功能（可选）
with st.expander("📤 如果需要上传文件"):
    uploaded_html = st.file_uploader("上传 index.html", type=['html'])
    uploaded_js = st.file_uploader("上传 flood_data.js", type=['js'])
    uploaded_geojson = st.file_uploader("上传 china_provinces.geojson", type=['geojson'])
    
    if uploaded_html and uploaded_js and uploaded_geojson:
        st.success("文件上传成功！请刷新页面")
        # 保存上传的文件
        with open('index.html', 'wb') as f:
            f.write(uploaded_html.getbuffer())
        with open('flood_data.js', 'wb') as f:
            f.write(uploaded_js.getbuffer())
        with open('china_provinces.geojson', 'wb') as f:
            f.write(uploaded_geojson.getbuffer())
        st.experimental_rerun()

# 底部信息
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 10px;'>
        毕业设计 · 中国水旱灾害可视化分析与设计 · 数据来源：中国水旱灾害统计数据集
    </div>
    """,
    unsafe_allow_html=True
)